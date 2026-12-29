"""Use LangChain's text splitter, Scikit-learn TF-IDF and FAISS to build the index.
Run from backend: python -m app.rag.ingest (requires requirements-dev.txt).
"""
import json
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    RecursiveCharacterTextSplitter=None
from ..core.config import ART, DATA
from .retriever import MAX_HYBRID_SCORE, LEXICAL_FLOOR

def main():
    docs = json.loads((DATA/'documents.json').read_text())
    if RecursiveCharacterTextSplitter:
        splitter = RecursiveCharacterTextSplitter(chunk_size=700,chunk_overlap=80)
        records = [dict(d,text=chunk) for d in docs for chunk in splitter.split_text(d['text'])]
        splitter_name='LangChain RecursiveCharacterTextSplitter'
    else:
        # Each curated record is already a short standalone passage. Refuse to
        # silently index an oversized paragraph if the optional splitter is absent.
        assert all(len(d['text'])<=700 for d in docs), 'Install langchain-text-splitters to chunk long documents'
        records = docs
        splitter_name='Curated short passages (LangChain splitter optional for rebuilding)'
    text = [r['text']+' '+r.get('keywords','') for r in records]
    vectorizer = TfidfVectorizer(ngram_range=(1,2),max_features=3500,
                               sublinear_tf=True,stop_words='english')
    vectors = vectorizer.fit_transform(text)
    joblib.dump(vectors,ART/'official_word_index.joblib',compress=3)
    joblib.dump(vectorizer,ART/'official_vectorizer.joblib',compress=3)
    (ART/'official_records.json').write_text(json.dumps(records))
    char = TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True,max_features=18000)
    matrix = char.fit_transform([r['problem']+' '+r.get('keywords','')+' '+r['text'] for r in records])
    joblib.dump((char,matrix),ART/'official_char_index.joblib',compress=3)
    meta = {'official':len(records),'documents':len(docs),'embedding':'TF-IDF (lexical vectors)',
            'splitter':splitter_name,'index':'FAISS when installed; equivalent sparse cosine fallback','min_score':.12,'word_only_evaluation_min_score':.12,
            'chat_lexical_floor':LEXICAL_FLOOR,'chat_selection':'topic alignment or lexical evidence; crop guide fallback','hybrid_max_score':MAX_HYBRID_SCORE,
            'mode':'extractive, source-linked response; no LLM'}
    (ART/'rag_meta.json').write_text(json.dumps(meta,indent=2))
    print(meta)

if __name__ == '__main__': main()
