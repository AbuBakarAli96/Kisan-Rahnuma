# V6 — simple viva guide
## 1. What is Kisan Rahnuma?
A farmer-query intelligence application. Historical CSV data tells us what types of questions farmers asked. A basic classifier predicts category. The assistant retrieves agricultural knowledge for wheat, rice and cotton. It does not certify a diagnosis.

## 2. What does each technology do?
- Python: backend and data analysis.
- Pandas: read CSV, filter data, count groups, calculate averages.
- NumPy: numerical arrays, correlation and ML metrics.
- Matplotlib/Seaborn: ten chart visualizations.
- React/Recharts: interactive UI using live API responses.
- Scikit-learn: TF-IDF and Logistic Regression; DummyClassifier is the baseline.
- LangChain: splits source summaries into pieces at index building time.
- FAISS: compares vectors using inner product; normalization makes that cosine similarity.
- FastAPI: connects Python services and React.
- Git/GitHub: change history. Docker: package backend. Render: target deployment after authorization.

## 3. ML vs RAG
ML predicts an existing category (e.g. Plant Protection). Retrieval finds relevant agricultural passages. The assistant formats retrieved summaries and actions with citations. No LLM is running. Strictly, this is extractive retrieval-grounded QA; generative RAG would use a language generator. Confirm teacher acceptance.

## 4. Explain TF-IDF
Term Frequency describes how often a word appears; Inverse Document Frequency downweights words common across documents. Their product gives each word a numerical weight. Character sequences help when exact words are misspelled.

## 5. Explain Logistic Regression
A supervised classification model despite the name regression. Training examples have query category labels. The model learns weights for the TF-IDF features and scores each class. Highest scoring class is prediction; low scores are uncertain. These scores are not calibrated diagnosis probabilities.

## 6. Why train/validation/test?
Train learns weights; validation chooses the low-confidence threshold; test is held out. Duplicate questions removed before split and answers/target labels excluded from features. Baseline selects the most frequent category. Macro F1 averages class F1 equally, useful for imbalance. Confusion matrix: actual vs predicted. Water Management has just 36 test rows; its score is less reliable. 76.69% is historical category accuracy, not plant disease accuracy.

## 7. Why CSV, no database?
Small read-only data fits in memory. Pandas reads CSV on startup; filters and calculations happen on demand. No login, persisted chat or transactional writes.

## 8. Spelling and context
query_normalizer.py lowercases text, replaces common misspellings and Roman Urdu phrases, then checks edit distance conservatively against a farming vocabulary. Damerau-Levenshtein counts insertion, deletion, substitution and adjacent swaps. chat_service.py detects crop/topic, keeps short context and asks for clarification. No LLM.

## 9. Demo order
Home chat -> rough wheat query -> follow-up patches -> rice growth -> sources. Overview -> Kaggle crop filter -> labeled category filter. Explore -> cotton + pest -> pagination. EDA -> plots and caveats. Predictions -> category and baseline. About -> sources and workflow.

## 10. Limitations/remaining work
Publication, deployment and LinkedIn submission require your account and permissions. Labeled source card has no explicit reuse license. No arbitrary chemical doses, live weather or market prices. Only three supported crops. Historical Indian data is not representative of Pakistani farms.


## V7 answer-first approach
- TF-IDF/FAISS finds similar agricultural passages. Character features tolerate spelling variation; crop and topic rules ground the selection. The fixed 75% threshold was removed because it blocked useful short queries.
- For generic symptoms, retrieve a multicausal guide and actionable checks; ask about crop stage only as a follow-up.
- For unfamiliar phrasing, use a general crop-care passage. Never fabricate a disease, chemical dose or live market information.
- The technical similarity score is still calculated in the API but hidden in the farmer interface. Historical classification accuracy is unchanged.
- 112 reviewed passages across wheat, rice and cotton; the project uses CSV/Pandas and local JSON knowledge with no database or LLM.
