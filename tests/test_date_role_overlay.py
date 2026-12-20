import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from viewer.batches import attach_date_roles

class DateRoleOverlayTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)
        source=b'fixture PDF';self.sha=hashlib.sha256(source).hexdigest()
        (self.folder/'source.pdf').write_bytes(source)
        self.text='Statement January 1 to January 31, 2020'
        self.save('downloads.json',dict(files=[dict(file_id='doc',sha256=self.sha,local_path='source.pdf')]))
        self.save('metrics.json',dict(files=[dict(file_id='doc',sha256=self.sha,page_count=1,extraction_path='native.json')]))
        self.save('native.json',dict(source_sha256=self.sha,pages=[dict(text=self.text)]))
        self.observation=dict(role='statement_reporting_period',pdf_page=1,native_quote='January 1 to January 31, 2020',period_start='2020-01-01',period_end='2020-01-31')
        self.review=dict(method='Date-role scope only',reviews=[dict(file_id='doc',source_sha256=self.sha,notes='No primary date',page_evidence=[dict(pdf_page=1,native_text_sha256=hashlib.sha256(self.text.encode()).hexdigest())],date_observations=[self.observation],layout_evidence=[],eligibility=dict(primary_date_assignment=False,verified_transactions=False))])
        self.pin()
        self.prepared=[(dict(file_id='doc',source_quality_review=dict(notes='Initial scope',date_observations=[],ocr_assessment=dict(native_replacement_accepted=False,notes=['Recognition incomplete']))),{}, {},None)]

    def save(self,name,value):
        (self.folder/name).write_text(json.dumps(value),encoding='utf-8')

    def pin(self):
        self.save('table-date-role-reviews.json',self.review)
        self.pinned={'table-date-role-reviews.json':hashlib.sha256((self.folder/'table-date-role-reviews.json').read_bytes()).hexdigest()}

    def test_overlay_keeps_ocr_and_initial_scope_without_assigning_primary_date(self):
        before=copy.deepcopy(self.prepared[0][0]['source_quality_review'])
        attach_date_roles(self.folder,self.pinned,self.prepared)
        quality=self.prepared[0][0]['source_quality_review']
        self.assertEqual(quality['notes'],before['notes'])
        self.assertEqual(quality['ocr_assessment'],before['ocr_assessment'])
        self.assertEqual(quality['date_observations'],[self.observation])
        self.assertEqual(quality['date_role_inspected_pdf_pages'],[1])
        self.assertNotIn('primary_date',self.prepared[0][0])
        with self.assertRaisesRegex(ValueError,'prior observations'):attach_date_roles(self.folder,self.pinned,self.prepared)

    def test_missing_pin_and_changed_page_or_period_fail_without_mutation(self):
        before=copy.deepcopy(self.prepared)
        with self.assertRaises(ValueError):attach_date_roles(self.folder,{},self.prepared)
        for changes in ({'native_quote':'absent'},{'period_start':'2020-02-01'}):
            self.review['reviews'][0]['date_observations']=[dict(self.observation,**changes)];self.pin()
            with self.assertRaises(ValueError):attach_date_roles(self.folder,self.pinned,self.prepared)
            self.assertEqual(self.prepared,before)

    def test_incomplete_coverage_and_promotion_are_rejected(self):
        self.review['reviews'][0]['eligibility']['verified_transactions']=True;self.pin()
        with self.assertRaises(ValueError):attach_date_roles(self.folder,self.pinned,self.prepared)
        self.review['reviews'][0]['eligibility']['verified_transactions']=False;self.pin()
        with self.assertRaisesRegex(ValueError,'coverage changed'):attach_date_roles(self.folder,self.pinned,[])
