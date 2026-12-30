# Kisan Rahnuma — IDS Semester Edition (V10 — Animated 3D farm & saved conversations)

A farmer-query intelligence and agricultural advisory project for Introduction to Data Science. The home page is a simple chat for wheat, rice and cotton. Open **Project dashboard** from the sidebar to reveal the separate pages that demonstrate the coursework requirements: historical CSV exploration, descriptive statistics, interactive Recharts charts, Logistic Regression predictions, model evaluation and methodology.

**No database, Ollama, cloud AI service, API key, authentication or LangGraph.** The assistant uses spelling normalization, a curated catalog, LangChain document chunking, TF-IDF/FAISS local similarity search and source-linked extracted guidance. It is an extractive retrieval-grounded assistant, not an LLM generating arbitrary text. If your instructor specifically expects a generative LLM in RAG, confirm acceptance of the extractive approach.

## Quick start — Windows PowerShell

1. Extract the entire ZIP to Downloads. Stop any old API server with Ctrl+C.
2. Open PowerShell and enter the extracted V10 backend. Change the path if your extraction folder is different.

        cd "$env:USERPROFILE\Downloads\Kisan_Rahnuma_v10_3D_Farm_and_History\kisan-rahnuma\backend"

### Option A: reuse your existing V7 Python environment

If you already installed the V7 packages, start V10 using that interpreter (your current directory must be the new backend):

        & "$env:USERPROFILE\Downloads\Kisan_Rahnuma_v7_Farmer_First\kisan-rahnuma\backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000. Keep this terminal open. No separate frontend command is needed because the built frontend is included.

### Option B: fresh environment (if the V7 interpreter is missing)

Run the following one at a time from the V10 backend directory. Use Python 3.11 or 3.12 (64-bit). Your previous log showed Python 3.11.

        py -3.11 -m venv .venv
        .\.venv\Scripts\python.exe -m pip install --upgrade pip
        .\.venv\Scripts\python.exe -m pip install -r requirements.txt
        .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

If py -3.11 fails, run py -0p to inspect versions, or python --version and use python -m venv .venv with a compatible version. If no compatible version exists, install Python first. Do not run the venv interpreter until venv creation succeeds. If port 8000 is busy, stop the old server or use port 8001 and open http://127.0.0.1:8001.

Alternative: double-click setup-windows.bat once, then start-windows.bat each time. No PowerShell activation is needed.

### Test the app

- **Guided conversation:** send "hi", choose Wheat, then type "my weat croo has some issue". The assistant should ask what changes you see. Type "yellow patches"; the assistant provides sourced guidance and asks whether the marks are flat or powdery. Selecting a crop alone is not a request for a generic care article.
- The 3 welcome cards select a crop. The welcome greeting uses the browser's local time, and each new conversation rotates through four question prompts.
- Click **Project dashboard** to access the required academic pages; it starts collapsed in farmer chat.

- Ask assistant: "my wheet leavs yelow strpes", "my rice cropp grouth vry low", "gandum ke patay peelay hain". Each should return practical guidance and linked sources immediately. Try a new topic, such as "rice leaves folded with silk", "cotton bolls are black and rotting", or "wheat crop falling over after rain".
- Overview: switch dataset and filter crop. The KPI totals change.
- Explore data: search "pest", filter cotton, sort or page the rows.
- EDA & insights: switch to labeled KCC to view query-type/state analysis.
- Predictions: select wheat and describe yellow rust/stripes. Inspect predicted query category, model probabilities, classification report and confusion matrix.
- About: trace dataset sources and limitations. Chat is preserved when changing pages, starting a new conversation or refreshing the browser.

### Frontend development (only if editing React)

Open a second PowerShell terminal in the V10 project root. Install Node.js 22+ LTS if needed.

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

Word TF-IDF similarity is combined with character TF-IDF similarity to handle misspellings; simple symptom/topic rules choose appropriate specific or broad passages. This is lexical vector retrieval, not neural embeddings or generative AI. The browser supplies short crop context in subsequent API calls. V10 stores conversations in browser localStorage only; the backend does not save them.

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
![Guided question](docs/screenshots/guided_question.png)
![Guided advice](docs/screenshots/guided_answer.png)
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


## V8 — guided conversation and simplified navigation

- When the farmer selects a crop or describes an unspecified problem, the chat asks a focused question rather than repeating general crop-care steps. Quick replies help describe symptoms; if the user only identifies a plant part, the next prompt asks what is visible on that part.
- If the farmer directly describes a symptom (or asks a specific cultivation question), the previous V7 answer-first retrieval remains in use. Crop-less symptom questions retain context when the user identifies the crop. For growth questions, crop age, leaf colour and water/weed observations are requested one at a time. The assistant does not ask for details already supplied in the case.
- The backend remains stateless. React sends the selected crop and recent user observations with each request. A new conversation or explicit crop selection starts a fresh case, except when a farmer has provided a symptom and is answering the crop clarification. Old quick replies are no longer clickable after the conversation advances.
- The welcome page contains exactly one tile per crop, adjusts the salutation to the browser's local clock (morning 05:00–11:59, afternoon 12:00–16:59, evening 17:00–21:59, otherwise Hello), and rotates four welcome prompts when a conversation is reset. The optional API greeting period is validated; no location or exact time is sent.
- The **Project dashboard** group preserves all the teacher's academic functionality. See docs/DASHBOARD_REQUIREMENTS.md for the requirement-to-page mapping. The exact suggested labels are not mandatory, but live KPIs, interactive charts and tables, EDA, a model prediction feature, and grounded assistance are required.
- No new database, LLM, account, training data or models. V7's 112 source passages and saved model artifacts are retained unchanged. Dialogue rules are not disease diagnosis.


## V9 — animated brand and agriculture welcome

- The selected magnifying glass and green leaf symbol represents inspection and crop care. The local transparent PNG is used in the sidebar, header, chat avatar and favicon.
- Every new conversation introduces the magnifying glass first, then its leaf, then the name, followed by a time-aware greeting and three crop choices. The composer is usable throughout; the animation does not delay the API.
- A locally bundled AI-generated illustration of a farmer inspecting a Punjab wheat field fades in below the welcome controls. It is illustrative, not a live image or field feed. The Describe → Analyze → Guide steps appear in order. All welcome art disappears as soon as a conversation begins.
- CSS handles the short entrance animations and responsive layout; the browser's reduced-motion preference is respected. There are no added runtime dependencies or requests to external image services.
- The backend, CSV data, ML classifier, retrieval logic and coursework pages are unchanged from V8. Existing Python environments and installed Node packages can be reused.
- `docs/browser_branding.py` tests the new visuals, including replay, mobile layout and reduced motion.

To update an existing V8 Git clone, extract the V8-to-V9 update-only archive directly into the clone root, replace matching files, then run `npm.cmd run build` in `frontend`. Do not overwrite your local `.venv` or publish restricted data.


## V10 — original Blender animation and browser conversation history

- A four-second seamless animated 3D miniature farm replaces the photograph: original modeled wheat, rice and cotton and a farmer moving his magnifier while the plants sway. Blender 4.3 rendered the animation; the frontend plays a small silent local MP4. This is pre-rendered 3D animation, not a live stream or a real-time WebGL renderer. An editable Blender project and procedural scene-generation script are in `design/blender/`. Blender is not required to run the web application. The animation has a pause/play control and respects reduced-motion preference.
- A cream logo tile replaces the old pale green tile. The green leaf-magnifier logo and staged welcome remain.
- Every nonempty conversation is saved immediately using browser localStorage (the storage key is `kisan-rahnuma.conversations.v1`). Starting a fresh conversation does not delete the old one. Select a conversation from the sidebar to resume its crop, context and sourced answers. Refresh or reopen the same app address in the same browser profile to restore the last active conversation. History includes single-chat deletion and Clear all.
- No login, registration, database, or server-side chat persistence is added. A shared browser profile shares its saved conversations; clearing browser site data, private browsing, changing origin or a storage quota error can prevent persistence. History does not sync between devices. A storage error is shown if persistence fails.
- The existing backend, training dataset, model and RAG artifacts remain byte-for-byte unchanged. See `docs/LOGIN_AND_HISTORY.md` for the future account design and `docs/browser_history_v10.py` for the integration tests.

To update an existing V9 clone: extract the update-only ZIP into the project root and replace matching files. Delete the unused previous photo at `frontend/src/assets/punjab-field.png` if still present. Run `npm.cmd run build` from the frontend. No new Python or Node dependencies.
