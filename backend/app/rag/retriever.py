"""Local TF-IDF + FAISS retrieval over curated agricultural passages only."""
import json
try:
    import faiss
except ImportError:
    faiss = None
import joblib
import numpy as np
from ..core.config import ART

MAX_HYBRID_SCORE = 1.19
# The lexical score ranks relevant passages; it is not a diagnostic probability.
# Explicit topic alignment is stronger evidence than wording overlap, especially
# for very short farmer questions. A modest lexical floor applies when no topic matches.
LEXICAL_FLOOR = 0.30

def normalized_similarity(raw_score):
    return min(1.0, max(0.0, raw_score / MAX_HYBRID_SCORE))

class Retriever:
    def __init__(self):
        self.records = {'official':json.loads((ART/'official_records.json').read_text())}
        self.vectorizer = joblib.load(ART/'official_vectorizer.joblib')
        self.word_matrix = joblib.load(ART/'official_word_index.joblib')
        self.char_vectorizer, self.char_matrix = joblib.load(ART/'official_char_index.joblib')
        if self.word_matrix.shape[0] != len(self.records['official']):
            raise ValueError('Rebuild the retrieval index: record count mismatch.')
        # FAISS is the standard runtime. A mathematically equivalent sparse
        # cosine search allows local testing/running if FAISS is unavailable.
        self.index = None
        if faiss is not None:
            dense = self.word_matrix.toarray().astype('float32')
            faiss.normalize_L2(dense)
            self.index = faiss.IndexFlatIP(dense.shape[1])
            self.index.add(dense)

    def word_scores(self,text):
        vector = self.vectorizer.transform([text])
        if not vector.nnz: return {}
        if self.index is not None:
            dense = vector.toarray().astype('float32')
            faiss.normalize_L2(dense)
            scores, ids = self.index.search(dense,self.index.ntotal)
            return {int(i):float(s) for s,i in zip(scores[0],ids[0]) if i>=0}
        scores = (self.word_matrix @ vector.T).toarray().ravel()
        return {i:float(s) for i,s in enumerate(scores)}

    def search(self,crop,text,name='official',k=3):
        """Word similarity search (no external embedding service)."""
        word = self.word_scores(text)
        rows = [dict(r,score=round(word[i],4))
                for i,r in enumerate(self.records['official'])
                if r['crop']==crop and word.get(i,0)>=.12]
        return sorted(rows,key=lambda r:r['score'],reverse=True)[:k]

    def chat_rank(self,crop,text,topics,k=12,include_rejected=False):
        """Word similarity + character similarity tolerates misspellings.
        Topic overlap helps separate familiar symptoms from vague questions."""
        char = (self.char_matrix @ self.char_vectorizer.transform([text]).T).toarray().ravel()
        word = self.word_scores(text)
        candidates = []
        for i,r in enumerate(self.records['official']):
            if r['crop'] != crop: continue
            matched_topics = sorted(set(topics)&set(r.get('topics',[])))
            overlap = bool(matched_topics)
            w,c = word.get(i,0.0),float(char[i])
            score = .60*w+.40*c+(.19 if overlap else 0)
            normalized = normalized_similarity(score)
            eligible = overlap or (normalized >= LEXICAL_FLOOR and w >= .10)
            if eligible or include_rejected:
                candidates.append(dict(r,score=round(score,4),normalized_score=round(normalized,8),word_score=round(w,6),
                                       character_score=round(c,6),topic_match=overlap,
                                       topic_bonus=.19 if overlap else 0.0,
                                       matched_topics=matched_topics,eligible=eligible,
                                       retrieval_query=text))
        return sorted(candidates,key=lambda r:r['normalized_score'],reverse=True)[:k]
