# How the actual similarity score is calculated

1. Normalize the query: lower-case, fix common misspellings/phrases, use supported crop and basic conversation context.
2. Detect the agricultural topic. Expand the search text with related keywords. This text is displayed in the chatbot calculation.
3. Convert the search text to a word TF-IDF vector using the same vocabulary fitted on the curated knowledge base.
4. FAISS compares the normalized word vector with normalized document vectors. Inner product of two unit vectors equals cosine similarity: W = dot(q,d) / (norm(q) * norm(d)). The word vectors use passage text and keywords.
5. A character TF-IDF vector (3–5-character n-grams) is compared with the corresponding character vectors for passage titles/problems, keywords and text. As the TF-IDF vectors are L2 normalized, their dot product is cosine similarity C.
6. If the requested retrieval topic matches a passage topic, add a fixed 0.19 bonus; otherwise add zero.
7. Hybrid relevance S = 0.60 W + 0.40 C + topic bonus. Range 0 to 1.19; coefficients are selected heuristics, not learned probabilities.

8. Normalize the hybrid score: N = S / 1.19. Display N × 100 as the actual percentage.
9. V7 does not require 75% lexical similarity. Crop filtering, topic alignment, TF-IDF relevance and curated triage determine which evidence is used. A matched topic may qualify even if the lexical score is low; a lexical candidate without topic alignment must satisfy the floor and safe selection rules. If no specific topic is supported, the crop-care guide supplies practical checks rather than a random disease match.

The API still returns score, normalized_score, eligible, component values and search text. The farmer chat does not display technical metrics or rejection status. The About page explains the retrieval method; ML model performance remains on Predictions. Score is retrieval relevance, not diagnostic probability. The word-only evaluation still uses 0.12, a separate method. See the V7 test report and knowledge-base index. 
