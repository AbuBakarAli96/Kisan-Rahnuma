# Kisan Rahnuma — IDS Semester Edition (V7 — Farmer-first advisory)

A farmer-query intelligence and agricultural advisory project for Introduction to Data Science. The home page is a simple chat for wheat, rice and cotton. Separate pages demonstrate the coursework requirements: historical CSV exploration, descriptive statistics, interactive Recharts charts, Logistic Regression predictions, model evaluation and methodology.

**No database, Ollama, cloud AI service, API key, authentication or LangGraph.** The assistant uses spelling normalization, a curated catalog, LangChain document chunking, TF-IDF/FAISS local similarity search and source-linked extracted guidance. It is an extractive retrieval-grounded assistant, not an LLM generating arbitrary text. If your instructor specifically expects a generative LLM in RAG, confirm acceptance of the extractive approach.

## Quick start — Windows PowerShell

1. Extract the entire ZIP to Downloads. Stop any old API server with Ctrl+C.
2. Open PowerShell and enter the extracted V7 backend. Change the path if your extraction folder is different.

        cd "$env:USERPROFILE\Downloads\Kisan_Rahnuma_v7_Farmer_First\kisan-rahnuma\backend"

### Option A: reuse your existing V6.2 Python environment

If you already installed the V6.2 packages, start V7 using that interpreter (your current directory must be the new backend):

        & "$env:USERPROFILE\Downloads\Kisan_Rahnuma_v6_2_Threshold_75\kisan-rahnuma\backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000. Keep this terminal open. No separate frontend command is needed because the built frontend is included.

### Option B: fresh environment (if the V6 interpreter is missing)

Run the following one at a time from the V7 backend directory. Use Python 3.11 or 3.12 (64-bit). Your previous log showed Python 3.11.

        py -3.11 -m venv .venv
        .\.venv\Scripts\python.exe -m pip install --upgrade pip
        .\.venv\Scripts\python.exe -m pip install -r requirements.txt
        .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

If py -3.11 fails, run py -0p to inspect versions, or python --version and use python -m venv .venv with a compatible version. If no compatible version exists, install Python first. Do not run the venv interpreter until venv creation succeeds. If port 8000 is busy, stop the old server or use port 8001 and open http://127.0.0.1:8001.

Alternative: double-click setup-windows.bat once, then start-windows.bat each time. No PowerShell activation is needed.

### Test the app

- Ask assistant: "my wheet leavs yelow strpes", "my rice cropp grouth vry low", "gandum ke patay peelay hain". Each should return practical guidance and linked sources immediately. Try a new topic, such as "rice leaves folded with silk", "cotton bolls are black and rotting", or "wheat crop falling over after rain".
- Overview: switch dataset and filter crop. The KPI totals change.
- Explore data: search "pest", filter cotton, sort or page the rows.
- EDA & insights: switch to labeled KCC to view query-type/state analysis.
- Predictions: select wheat and describe yellow rust/stripes. Inspect predicted query category, model probabilities, classification report and confusion matrix.
- About: trace dataset sources and limitations. Chat stays in memory when changing pages.

### Frontend development (only if editing React)

Open a second PowerShell terminal in the V7 project root. Install Node.js 22+ LTS if needed.

        cd frontend
        npm ci
        npm run dev

Visit http://127.0.0.1:5173 while the backend runs at port 8000. To rebuild the bundled frontend, run npm run build. Refresh http://127.0.0.1:8000.

## Data provenance and two datasets

| Dataset | How used | Rows |
|---|---|---:|
| [Farmers Call Query (KCC) Data (Kaggle)](https://www.kaggle.com/datasets/daskoushik/farmers-call-query-data-qa) | EDA, derived data exploration | 178,939 original; 7,949 cleaned single-supported-crop records |
| [KCC Cleaned English Dataset (Hugging Face)](https://huggingface.co/datasets/AnmolNimmala0/KCC-cleaned-english-dataset) | Historical labeled EDA, query category training and test | 30,000 sample |
| Curated agricultural source summaries | Farmer-facing retrieval only | 112 passages |

The Kaggle raw file has ONLY questions and answers. 123 answers were missing; blank text is removed and questions deduplicated by normalized text. Crop is derived only when one supported crop is explicitly named (rice/paddy, wheat, cotton). Original Kaggle Q&A text is withheld from the exported CSV; only record ID, explicit crop and word counts are meaningful. Type and state are blank (not supplied). The labeled sample uses actual crop, category and state columns, with documented label merging. Historical answers and dose-bearing questions are withheld. Basic phone/email/name masking is not a complete privacy audit.

Historical Indian records are not real-time Pakistani data or independent diagnosis labels. The Kaggle listing was recorded as CC0 in the prior audit; rights/privacy review is still necessary. The labeled dataset card did not state an explicit reuse license; use the supplied artifacts privately for educational evaluation only while permissions are unresolved. **Do not publish the labeled CSV, trained model or an application exposing them until reuse permissions and privacy review are complete.** A different properly authorized labeled dataset may be needed for public submission.

## Architecture — easy to explain

    Kaggle questions/answers -> Python/Pandas/NumPy -> derived CSV -> Recharts + EDA
    Labeled KCC -> cleaning -> TF-IDF -> Logistic Regression -> category prediction
    Curated documents -> LangChain splitter -> TF-IDF vectors -> FAISS index
    Farmer query -> spelling normalization -> crop + category -> retrieve -> source-linked reply
    FastAPI serves CSV summaries, filters, prediction, and retrieval
    React fetches API data -> Chat, Overview, Explore, EDA, Predictions, About

Word TF-IDF similarity is combined with character TF-IDF similarity to handle misspellings; simple symptom/topic rules choose appropriate specific or broad passages. This is lexical vector retrieval, not neural embeddings or generative AI. No chat history is saved; the browser supplies short context in subsequent API calls.

## Results and reproducibility
- Baseline: majority-class classifier test accuracy 40.69%, macro F1 0.0964.
- Logistic Regression: test accuracy 76.69%, macro F1 0.6852.
- Stratified split: 21,000 train, 4,500 validation, 4,500 test. Normalized duplicate questions removed before split; only crop and question are inputs.
- These metrics are the original model's held-out results, not V6 farm diagnosis accuracy. V6 retains the model and split; the prediction API accepts normalized rough input. Weak minority class performance and domain transfer remain limitations.
- Ten generated figures, EDA output and notebook are included. See ml/reports/EDA_findings.md.
- The local app is already trained and indexed. Do not rebuild anything just to run it.

For notebooks, use the V6 venv (or existing V3 environment) from the backend:

        .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
        cd ..
        .\backend\.venv\Scripts\python.exe ml/src/eda.py
        .\backend\.venv\Scripts\python.exe -m jupyter notebook

Open ml/notebooks/02_eda.ipynb and run all cells. 01_inspect.ipynb describes inspection; 03_model.ipynb displays saved metrics, baseline and confusion matrix. To reproduce training, obtain the original datasets after checking permissions. Raw files are deliberately excluded from the ZIP. See docs/REBUILD_AND_DEPLOY.md.

## API endpoints
At http://127.0.0.1:8000/docs (FastAPI Swagger):
- GET /api/v1/health — loaded datasets/model/index.
- GET /api/v1/meta/options — filters, source metadata, evaluation and knowledge sources.
- GET /api/v1/stats/summary?source=kaggle&crop=rice — KPIs.
- GET /api/v1/stats/charts?source=labelled&crop=wheat — chart series.
- GET /api/v1/queries?source=labelled&search=rust&page=1 — filtered records.
- POST /api/v1/predict — {"crop":"wheat","description":"yellow rust stripes on leaves"}.
- POST /api/v1/chat — {"query":"my rice grows slowly"}; optional previous crop/question context.

## Testing
From backend, after installing dev requirements: python -m pytest -q (use venv interpreter). Tests cover startup, CSV summaries, filters and pagination, model outputs, source references, misspelling, context, validation, arithmetic and answer-first behavior across the expanded topic collection, including optional follow-up and unfamiliar symptom fallback. Browser tests are in docs/browser_smoke.py; browser installation is required only for those tests.

## Docker, GitHub and Render
Backend Dockerfile, Render blueprint, .env.example, .gitignore and instructions are included. Public deployment and GitHub publication have not been performed: they require your account and data permissions. See docs/REBUILD_AND_DEPLOY.md. Final submission still needs your real GitHub, deployed frontend/backend and LinkedIn post URLs.

## Project structure
    kisan-rahnuma/
      backend/
        app/main.py                      FastAPI entry point
        app/routers/routes.py            API endpoints
        app/repositories/queries.py      CSV/Pandas filters and pages
        app/services/stats_service.py    Real data statistics
        app/services/chat_service.py     Source-grounded answer flow
        app/services/query_normalizer.py Spelling and phrase correction
        app/ml/predictor.py              Saved Logistic Regression classifier
        app/rag/ingest.py                LangChain chunking and FAISS indexing
        app/rag/retriever.py             Word/character similarity search
        data/                            Cleaned CSVs + source summaries
        artifacts/                       Trained model, index, evaluation
        tests/
      frontend/src/ChatApp.tsx           Main conversation + navigation
      frontend/src/DataPages.tsx         Overview, Explore, EDA, Predictions, About
      frontend/src/api/client.ts        API requests
      frontend/dist/                    Built frontend, ready to use
      ml/src/                           Cleaning, EDA, training
      ml/notebooks/                     Jupyter notebooks
      ml/reports/                       Figures and findings
      docs/                             Teacher requirements, viva guide, setup/tests

## Screenshots of the local app
![Farmer chat](docs/screenshots/chat_home.png)
![Rice growth advice](docs/screenshots/chat_answer.png)
![Live Kaggle dashboard](docs/screenshots/overview.png)
![ML prediction](docs/screenshots/predictions.png)

## V7 — farmer-first answers and wider three-crop coverage

- The fixed 75% gate is removed. Crop and detected topic select relevant evidence; the word and character TF-IDF score ranks passages. Strong lexical matches can help select safe guidance. Unfamiliar wording uses a curated crop care checklist, not an invented diagnosis.
- All technical retrieval scores and rejection labels are removed from the chat UI (the API still provides truthful raw and normalized values for academic evaluation). The separate ML Predictions page remains available.
- The answer explains what could be happening, gives practical source-linked steps, and asks optional follow-up questions only after providing guidance.
- 112 curated passages cover wheat, rice and cotton. This extends the 66 passages in V6.2 by 46 original summaries of verified agricultural references, including Punjab Agriculture, IRRI, CCRI Multan and university extension. See docs/KNOWLEDGE_BASE.md. The local historical datasets and Logistic Regression classification model are unchanged.
- LangChain and FAISS remain part of the local retrieval pipeline. The prebuilt sparse word matrix also supports equivalent cosine retrieval if FAISS is unavailable. The index is built in memory at startup. No database, server-side farmer account, LLM, cloud AI key or paid service is added.
- A general crop guide is not a diagnosis. The system cannot know current field conditions without observations, and cannot invent a chemical dosage or live weather/market price. It is intended to help farmers decide what to inspect and do next, not replace local extension review.
