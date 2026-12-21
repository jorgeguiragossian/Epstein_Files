"""Verified component boundaries, explicit fallback and word-source isolation."""
import copy
import hashlib
import unittest
from viewer.period_pages import reviewed_periods, select_period_pages, attach_page_scopes
from viewer.wordcloud import build_word_index, word_cloud


class PeriodPageTests(unittest.TestCase):
    def setUp(self):
        self.observations = [dict(role='statement_reporting_period', period_start='2020-01-01',
            period_end='2020-01-31', pdf_page=1, page_scope=dict(pdf_page_start=1, pdf_page_end=2)),
            dict(role='statement_reporting_period', period_start='2020-02-01',
            period_end='2020-02-29', pdf_page=3, page_scope=dict(pdf_page_start=3, pdf_page_end=3))]
        self.doc = dict(id='EFTA00000001', dataset=1, page_count=3,
            date_review=dict(status='dated', primary_date='2021-01-01'),
            source_quality_review=dict(date_observations=self.observations),
            pages=[dict(number=n, text=text, name_mentions=[dict(id='person')] if n != 2 else [])
                   for n, text in enumerate(['apple apple', 'banana', 'cherry cherry cherry'], 1)])

    def test_inclusive_open_empty_and_union(self):
        periods = reviewed_periods(self.doc)
        for start, end, expected in [('2020-01-31','2020-01-31',{1,2}),
                ('2020-02-01','2020-02-01',{3}), ('2020-01-31','2020-02-01',{1,2,3}),
                ('','2020-01-31',{1,2}), ('2020-02-01','',{3}), ('2019-01-01','2019-12-31',set())]:
            with self.subTest(start=start, end=end):
                self.assertEqual(select_period_pages(periods, [1,2,3], start, end)[0], expected)
        selected, scope = select_period_pages(periods + [periods[0]], [1,2,3])
        self.assertEqual(selected, {1,2,3})
        self.assertEqual(scope, dict(mode='reviewed_pages', period_page_count=3))
        disjoint=copy.deepcopy(periods)
        disjoint[1]['page_scope']=dict(pdf_page_start=4,pdf_page_end=4)
        self.assertEqual(select_period_pages(disjoint,range(1,6))[0],{1,2,4})

    def test_missing_matching_scope_falls_back_but_nonmatching_does_not(self):
        del self.observations[1]['page_scope']
        periods = reviewed_periods(self.doc)
        self.assertEqual(select_period_pages(periods,[1,2,3],'','2020-01-31')[0],{1,2})
        selected, scope = select_period_pages(periods,[1,2,3])
        self.assertEqual(selected,{1,2,3})
        self.assertEqual(scope['mode'],'whole_document_fallback')

    def test_invalid_scopes_fail_instead_of_silent_fallback(self):
        for scope in [None, {}, dict(pdf_page_start=True,pdf_page_end=2),
                dict(pdf_page_start=0,pdf_page_end=2),dict(pdf_page_start=2,pdf_page_end=1),
                dict(pdf_page_start=1,pdf_page_end=4),dict(pdf_page_start=2,pdf_page_end=2)]:
            with self.subTest(scope=scope):
                doc=copy.deepcopy(self.doc)
                doc['source_quality_review']['date_observations'][0]['page_scope']=scope
                with self.assertRaises(ValueError): reviewed_periods(doc)
        with self.assertRaises(ValueError):
            select_period_pages(reviewed_periods(self.doc),[1,3])

    def test_word_counts_and_person_filter_use_same_pages(self):
        index=build_word_index([self.doc])
        january=word_cloud(index,['person'],date_basis='reporting_period',date_to='2020-01-31')
        self.assertEqual(january['selected_pages'],2)
        self.assertEqual({r['term'] for r in january['terms']},{'apple','banana'})
        self.assertEqual(january['period_scope'],dict(reviewed_page_documents=1,whole_document_fallback_documents=0))
        named=word_cloud(index,['person'],date_basis='reporting_period',date_to='2020-01-31',person='person')
        self.assertEqual(named['selected_pages'],1)
        self.assertEqual(named['terms'][0]['sources'],[dict(file_id=self.doc['id'],page=1,count=2)])
        primary=word_cloud(index,['person'])
        self.assertEqual(primary['selected_pages'],3)
        self.assertNotIn('period_scope',primary)
        self.observations.append(copy.deepcopy(self.observations[0]))
        self.assertEqual(word_cloud(build_word_index([self.doc]),['person'],date_basis='reporting_period',date_to='2020-01-31'),january)

    def evidence(self):
        metric=dict(file_id=self.doc['id'],page_count=3,sha256='source',
                    source_quality_review=copy.deepcopy(self.doc['source_quality_review']))
        components=[]
        for obs in metric['source_quality_review']['date_observations']:
            scope=obs.pop('page_scope')
            components.append({k:obs[k] for k in ['role','period_start','period_end']} | scope)
        extracted=dict(pages=[dict(page=p['number'],text=p['text']) for p in self.doc['pages']])
        evidence=[dict(pdf_page=n, printed_page=i, printed_total=total,
            native_text_sha256=hashlib.sha256(extracted['pages'][n-1]['text'].encode()).hexdigest())
            for n,i,total in [(1,1,2),(2,2,2),(3,1,1)]]
        manifest=dict(schema_version=1,method='header/footer review',reviewed_on='2026-12-21',
            reviews=[dict(file_id=self.doc['id'],source_sha256='source',pdf_pages=3,
                          components=components,page_evidence=evidence,scope='Component membership only')])
        return [(metric,{},extracted,None)],manifest

    def test_source_bound_overlay_and_atomic_rejection(self):
        prepared,manifest=self.evidence()
        attach_page_scopes(prepared,manifest)
        self.assertEqual(reviewed_periods(prepared[0][0]),reviewed_periods(self.doc))
        for fault in ['source','text','missing','pagination','period','overlap','late_duplicate']:
            with self.subTest(fault=fault):
                prepared,manifest=self.evidence()
                original=copy.deepcopy(prepared)
                row=manifest['reviews'][0]
                if fault=='source': row['source_sha256']='changed'
                if fault=='text': row['page_evidence'][0]['native_text_sha256']='changed'
                if fault=='missing': row['page_evidence'].pop()
                if fault=='pagination': row['page_evidence'][1]['printed_total']=4
                if fault=='period': row['components'][0]['period_start']='2019-01-01'
                if fault=='overlap': row['components'][0]['pdf_page_end']=3
                if fault=='late_duplicate': manifest['reviews'].append(copy.deepcopy(row))
                with self.assertRaises(ValueError): attach_page_scopes(prepared,manifest)
                self.assertEqual(prepared,original)

    def deferred_evidence(self):
        prepared,manifest=self.evidence()
        row=manifest['reviews'].pop()
        row.pop('components')
        row.update(status='unresolved',scope='Mixed sections: no range accepted.',
            periods=[{k:o[k] for k in ('role','period_start','period_end','pdf_page')}
                     for o in prepared[0][0]['source_quality_review']['date_observations']])
        manifest['deferred_reviews']=[row]
        return prepared,manifest

    def test_unresolved_review_is_visible_without_promoting_ranges(self):
        prepared,manifest=self.deferred_evidence()
        attach_page_scopes(prepared,manifest)
        quality=prepared[0][0]['source_quality_review']
        self.assertEqual(quality['reporting_period_boundary_review']['status'],'unresolved')
        self.assertEqual(quality['reporting_period_boundary_review']['inspected_pdf_pages'],[1,2,3])
        self.assertNotIn('reporting_period_page_review',quality)
        self.assertTrue(all('page_scope' not in o for o in quality['date_observations']))
        doc=dict(page_count=3,source_quality_review=quality)
        pages,selection=select_period_pages(reviewed_periods(doc),[1,2,3],'2020-01-01','2020-01-31')
        self.assertEqual(pages,{1,2,3})
        self.assertEqual(selection['mode'],'whole_document_fallback')

    def test_unresolved_review_rejects_changed_period_status_and_page_evidence(self):
        for fault in ['period','status','source','page','duplicate','promotion','components']:
            with self.subTest(fault=fault):
                prepared,manifest=self.deferred_evidence();original=copy.deepcopy(prepared)
                row=manifest['deferred_reviews'][0]
                if fault=='period':row['periods'][0]['period_start']='2019-01-01'
                if fault=='status':row['status']='accepted'
                if fault=='source':row['source_sha256']='changed'
                if fault=='page':row['page_evidence'].pop()
                if fault=='duplicate':manifest['deferred_reviews'].append(copy.deepcopy(row))
                if fault=='components':row['components']=[]
                if fault=='promotion':
                    prepared[0][0]['source_quality_review']['date_observations'][0]['page_scope']=dict(pdf_page_start=1,pdf_page_end=2)
                    original=copy.deepcopy(prepared)
                with self.assertRaises(ValueError):attach_page_scopes(prepared,manifest)
                self.assertEqual(prepared,original)

    def test_invalid_deferred_review_does_not_partly_attach_accepted_ranges(self):
        prepared,manifest=self.evidence()
        other,unresolved=self.deferred_evidence()
        other[0][0]['file_id']='EFTA00000002'
        row=unresolved['deferred_reviews'][0];row['file_id']='EFTA00000002'
        row['periods'][0]['period_start']='changed'
        prepared+=other;manifest['deferred_reviews']=[row];original=copy.deepcopy(prepared)
        with self.assertRaises(ValueError):attach_page_scopes(prepared,manifest)
        self.assertEqual(prepared,original)
