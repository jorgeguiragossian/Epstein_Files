"""NLTK-style, explicitly engineered features. No built-in text vectorizers."""
import collections,math,re,statistics
from nltk.tokenize import RegexpTokenizer
TOKENIZER=RegexpTokenizer(r"[A-Za-z]+(?:'[A-Za-z]+)?")
STOP=set('a an the and or but if of to in on at for from by with as is are was were be been being it its this that these those i you he she we they me my your our their his her them us not no do does did have has had will would can could should may must shall also any all each more than then there here which who what when where how into about'.split())
CONFIGS={
 'nb_raw_unigrams_1000':dict(clean=False,k=1000,bigrams=0,structure=False,algorithm='nb'),
 'nb_clean_unigrams_500':dict(clean=True,k=500,bigrams=0,structure=False,algorithm='nb'),
 'nb_clean_unigrams_1000':dict(clean=True,k=1000,bigrams=0,structure=False,algorithm='nb'),
 'nb_clean_bigrams':dict(clean=True,k=1000,bigrams=500,structure=False,algorithm='nb'),
 'nb_clean_structure':dict(clean=True,k=1000,bigrams=0,structure=True,algorithm='nb'),
 'nb_combined':dict(clean=True,k=1000,bigrams=500,structure=True,algorithm='nb'),
 'svm_combined':dict(clean=True,k=1000,bigrams=500,structure=True,algorithm='svm')}
def cleaned(text):
    lines=[]
    for line in text.splitlines():
        s=line.strip()
        if re.search(r'^(?:EFTA\S*|(?:SDNY|GM_GLSDNY|GM_GJ_SDNY|DB-SDNY)[_ -]\S*)',s,re.I):continue
        if re.search(r'^(?:https?://|file://|Page\s+\d+\s+(?:of|$)|CONFIDENTIAL\s*(?:$|[-—]))',s,re.I):continue
        lines.append(line)
    return '\n'.join(lines)
def words(text,do_clean):
    result=TOKENIZER.tokenize((cleaned(text) if do_clean else text).lower())
    return [w for w in result if w not in STOP] if do_clean else result
def frequent(items,k):
    c=collections.Counter(items);return [x for x,n in sorted(c.items(),key=lambda p:(-p[1],p[0]))[:k]]
def structure_features(text):
    """Custom genre-independent structure profile; fixed thresholds, no target metadata."""
    lines=[s.strip() for s in cleaned(text).splitlines() if s.strip()];chars=''.join(lines);den=max(1,len(chars));ws=TOKENIZER.tokenize(chars.lower());counts=collections.Counter(ws)
    entropy=-sum((n/max(1,len(ws)))*math.log2(n/max(1,len(ws))) for n in counts.values())
    metrics=dict(line_count=len(lines),median_line_length=statistics.median(map(len,lines)) if lines else 0,short_line_fraction=sum(len(s)<25 for s in lines)/max(1,len(lines)),digit_fraction=sum(c.isdigit() for c in chars)/den,currency_fraction=sum(c in '$£€' for c in chars)/den,uppercase_fraction=sum(c.isupper() for c in chars)/den,lexical_entropy=entropy,header_lines=sum(bool(re.match(r'(?i)(from|to|sent|subject|cc|date)\s*:',s)) for s in lines),numbered_lines=sum(bool(re.match(r'^\d+[.)]\s',s)) for s in lines),token_count=len(ws))
    cutoffs=dict(line_count=[10,25,50],median_line_length=[20,50,90],short_line_fraction=[.25,.5,.75],digit_fraction=[.02,.08,.2],currency_fraction=[.001,.01],uppercase_fraction=[.1,.3,.6],lexical_entropy=[4,5,6],header_lines=[1,3,5],numbered_lines=[1,3,6],token_count=[60,150,300])
    return {f'structure:{name}>={cutoff}':metrics[name]>=cutoff for name,thresholds in cutoffs.items() for cutoff in thresholds}
def fit_space(texts,config):
    tokenized=[words(t,config['clean']) for t in texts]
    return dict(unigrams=frequent((w for doc in tokenized for w in doc),config['k']),bigrams=frequent(((a,b) for doc in tokenized for a,b in zip(doc,doc[1:])),config['bigrams']),config=config)
def bag_of_words_features(tokens,vocabulary):
    present=set(tokens)
    return {f'word:{w}':w in present for w in vocabulary}

def bigram_features(tokens,vocabulary):
    present=set(zip(tokens,tokens[1:]))
    return {f'bigram:{a} {b}':(a,b) in present for a,b in vocabulary}

def combined_features(text,space):
    """Combine explicitly selected lexical and structural feature functions."""
    c=space['config'];ws=words(text,c['clean'])
    features=bag_of_words_features(ws,space['unigrams'])
    features.update(bigram_features(ws,space['bigrams']))
    if c['structure']:features.update(structure_features(text))
    return features

feature_dict=combined_features
