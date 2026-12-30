# Kisan Rahnuma 🌾

**A source-grounded agricultural advisory assistant and data science dashboard for wheat, rice and cotton.**

Kisan Rahnuma is an Introduction to Data Science (IDS) semester project that helps farmers describe crop problems in their own words, understand possible causes and find practical next steps using agricultural reference material. It also provides an interactive dashboard for exploring historical farmer queries and demonstrating the machine learning workflow.

**Developer:** Abu Bakar Ali  
**Version:** 10.0 — guided conversation, animated 3D farm and saved chat history

## Live project

| Resource | Link |
| --- | --- |
| Farmer assistant and project dashboard | [Open the live application](https://kisan-rahnuma-web.onrender.com/) |
| FastAPI backend | [Backend service](https://kisan-rahnuma.onrender.com/) |
| Interactive API documentation | [Swagger UI](https://kisan-rahnuma.onrender.com/docs) |
| Backend health check | [Health status](https://kisan-rahnuma.onrender.com/api/v1/health) |
| Source code | [GitHub repository](https://github.com/AbuBakarAli96/Kisan-Rahnuma) |

The frontend and backend are deployed separately on Render. If the backend is idle, allow it time to start before testing the assistant.

## Problem and proposed solution

Farmers may describe crop symptoms using incomplete sentences, misspelled words or everyday language. Finding relevant agricultural information can be difficult without knowing the technical terms for a problem.

Kisan Rahnuma combines text preprocessing, machine learning and local document retrieval to understand farmer queries and present source-linked guidance. Its conversational interface asks focused follow-up questions when necessary, while a separate academic dashboard makes the underlying datasets and model performance accessible.

## Key features

- **Three supported crops:** wheat, rice and cotton.
- **Guided farmer conversations:** understands common rough English, spelling mistakes and selected Roman Urdu agricultural terms.
- **Source-grounded assistance:** identifies relevant agricultural documents, presents actionable steps and includes source references.
- **Context-aware questions:** retains the selected crop and recent observations during a conversation.
- **Query classification:** predicts the agricultural query category with a trained Scikit-learn model.
- **Interactive dashboard:** dataset-based KPIs, filters, searchable tables, Recharts visualizations and a model evaluation page.
- **Exploratory Data Analysis:** ten Matplotlib/Seaborn figures and reproducible analysis code.
- **Saved conversations:** chat history is stored in the user's browser using localStorage; no login or database is required.
- **Animated welcome:** original pre-rendered Blender farm animation, animated branding and a time-aware greeting.
- **Independent backend and frontend deployment:** FastAPI Docker web service and React static site on Render.

## Screenshots

### Farmer assistant

![Animated welcome screen](docs/screenshots/v10_animated_welcome.png)

### Guided conversation

![Agricultural guidance with follow-up questions](docs/screenshots/guided_answer.png)

### Conversation history

![Saved conversations](docs/screenshots/v10_saved_history.png)

### Dashboard and EDA

![Dataset overview and KPIs](docs/screenshots/overview.png)

![EDA and insights](docs/screenshots/eda.png)

### Machine learning predictions

![Query classification and evaluation](docs/screenshots/predictions.png)

## Technologies

| Area | Tools |
| --- | --- |
| Frontend | React, TypeScript, Vite, Recharts, CSS |
| Backend | Python, FastAPI, Uvicorn |
| Data processing and storage | Pandas, NumPy, CSV, JSON |
| EDA | Matplotlib, Seaborn, Jupyter |
| Machine learning | Scikit-learn, TF-IDF, Logistic Regression, Joblib |
| Retrieval | LangChain text splitting, TF-IDF vectorization, FAISS |
| Visual assets | Blender |
| Testing | Pytest and frontend/browser checks |
| Version control and deployment | Git, GitHub, Docker, Render |

## Datasets and preprocessing

| Source | Records | Purpose |
| --- | ---: | --- |
| [Farmers Call Query (KCC) Data — Kaggle](https://www.kaggle.com/datasets/daskoushik/farmers-call-query-data-qa) | 178,939 raw; 7,949 derived records | Historical data exploration and EDA |
| [KCC Cleaned English Dataset — Hugging Face](https://huggingface.co/datasets/AnmolNimmala0/KCC-cleaned-english-dataset) | 30,000 cleaned labeled records | Query classification and labeled data analysis |
| Curated agricultural sources | 112 passages | Source-grounded farmer assistance |

The original Kaggle file contains questions and answers, not crop, state or query-type labels. Crop is derived from explicit crop terms; only records referring to one supported crop are retained. Missing/blank text and normalized duplicate questions are removed. The derived Kaggle export contains record identifiers, crop labels derived from the text, and question/answer lengths rather than original Q&A text. State and query type remain unavailable for this dataset.

The separate labeled KCC dataset provides crop, question category and state information used for ML training and labeled EDA. The preprocessing code normalizes text, removes duplicate questions before splitting, maps categories and prepares CSVs. The two datasets are kept distinct so that the dashboard does not invent missing metadata.

**EDA findings:** the filtered Kaggle data is strongly imbalanced (7,760 rice, 178 wheat, 11 cotton). Therefore its historical query counts cannot be interpreted as relative disease prevalence or agricultural production. The labeled dataset supports category and state analysis. See [EDA findings](ml/reports/EDA_findings.md) and the notebooks for figures and interpretation.

**Data responsibility:** These are historical Indian agricultural query records, not live conditions in Pakistan or confirmed diagnosis labels. The original dataset audit recorded the Kaggle listing as CC0; the labeled dataset card did not state an explicit reuse license. Public redistribution of the labeled dataset and model requires appropriate reuse permissions and privacy review. Basic text masking is not a complete privacy audit. See the [dataset audit](docs/Dataset_Audit.md) and source listings. Raw source files are not included in the project.

## How the system works

```mermaid
flowchart TD
    A[Farmer submits a question] --> B[FastAPI backend]
    B --> C[Spelling and phrase normalization]
    C --> D[Identify crop and conversational context]
    D --> E[ML query category prediction]
    D --> F[Retrieve relevant agricultural passages]
    E --> G[Assemble source-linked guidance]
    F --> G
    G --> H[Answer and practical steps in React]
    H --> I[Optional focused follow-up]
    I --> A
```

### 1. Data science and machine learning

Pandas and NumPy prepare the datasets. The query-classification model converts the crop and query text into TF-IDF features and uses Logistic Regression to predict a category, such as plant protection or cultural practices. The model is evaluated using a held-out test set, accuracy, macro F1 and a classification report/confusion matrix.

| Evaluation measure | Majority-class baseline | Logistic Regression |
| --- | ---: | ---: |
| Test accuracy | 40.69% | **76.69%** |
| Macro F1 | 0.0964 | **0.6852** |

Stratified split: 21,000 training, 4,500 validation and 4,500 test records. These are the saved model's historical query-category results, not disease diagnosis accuracy or farmer-answer accuracy. Minority-category performance and transfer to new real-world queries remain limitations.

### 2. Retrieval-augmented assistance

The assistant's knowledge base is separate from the historical query datasets. It contains summaries of agricultural guidance from institutions and extension resources including Punjab Agriculture, IRRI and university extension services.

1. LangChain's recursive text splitter prepares document chunks.
2. TF-IDF transforms text into numerical vectors.
3. FAISS supports local vector retrieval; a sparse cosine-similarity path is available when FAISS is unavailable.
4. Word and character similarity, crop context and symptom/topic rules help rank relevant passages, including queries with misspellings.
5. The backend assembles the reply from relevant passages, practical steps and source references. It asks focused questions when observations are incomplete.

This is an **extractive, retrieval-grounded RAG-style assistant**. It does not use a generative LLM, an external AI API or a neural embedding service. Similarity scores measure relevance, not certainty of a crop diagnosis. Version 10 retains the farmer-first retrieval policy introduced in V7 instead of rejecting every passage below a fixed 75% cutoff.

### 3. Data dashboard

The React frontend requests actual CSV-derived data from FastAPI:

- **Overview:** record counts and other KPIs with dataset/crop filters.
- **Explore data:** search, filter, sort and page historical records.
- **EDA & insights:** interactive charts and descriptive statistics.
- **Predictions:** query category prediction, model probabilities and evaluation.
- **Ask assistant:** source-grounded agricultural advice.
- **About:** data sources, methodology and limitations.

No hardcoded demonstration dataset is substituted for the API's statistics.

## Run locally

### Prerequisites

- Git
- Python 3.11 or 3.12
- Node.js 22 LTS and npm

### Step 1 — clone the repository

```powershell
git clone https://github.com/AbuBakarAli96/Kisan-Rahnuma.git
cd Kisan-Rahnuma
```

### Step 2 — start the backend

Open PowerShell from the project root and execute each command separately:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Keep this terminal running. If you have Python 3.12 instead, use `py -3.12 -m venv .venv`. To list installed Python versions, run `py -0p`.

- API documentation: <http://127.0.0.1:8000/docs>
- Health endpoint: <http://127.0.0.1:8000/api/v1/health>

For subsequent launches, reuse the virtual environment and run the last command again.

### Step 3 — start the frontend

Open a **second PowerShell terminal at the repository root**:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open <http://127.0.0.1:5173>. Vite proxies the local API requests to the backend. Keep both terminals open.

To build the frontend for production, run `npm.cmd run build` from the frontend directory. The build output is generated in `frontend/dist`.

### Step 4 — test the application

- Check that the health endpoint reports the model, retrieval index and CSV dataset as loaded.
- Open the chat and enter: `my wheet leavs yelow strpes`.
- Start a new conversation, select Rice, and describe slow crop growth.
- Check the provided guidance and source references.
- Reopen an earlier conversation from the sidebar.
- Open the Project dashboard, change filters, inspect charts, and test a prediction.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/v1/health` | Model, dataset and index status |
| GET | `/api/v1/meta/options` | Filter options and model/source metadata |
| GET | `/api/v1/stats/summary` | Filtered KPIs |
| GET | `/api/v1/stats/charts` | Chart data |
| GET | `/api/v1/queries` | Searchable, filtered records |
| POST | `/api/v1/predict` | ML query category prediction |
| POST | `/api/v1/chat` | Agricultural assistant response |

Example request to the chat endpoint:

```json
{
  "query": "My wheat leaves have yellow stripes. What should I do?"
}
```

Full request schemas and responses are available in the [live Swagger UI](https://kisan-rahnuma.onrender.com/docs).

## Project structure

```text
Kisan-Rahnuma/
├── backend/
│   ├── app/
│   │   ├── core/           # Configuration and errors
│   │   ├── ml/             # Model prediction
│   │   ├── rag/            # Indexing and document retrieval
│   │   ├── repositories/   # CSV data access
│   │   ├── routers/        # API endpoints
│   │   ├── schemas/        # Request validation
│   │   └── services/       # Chat, normalization and statistics
│   ├── data/               # CSV datasets and knowledge documents
│   ├── artifacts/          # Model and retrieval artifacts
│   ├── tests/              # Backend tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # React application and visual assets
├── ml/
│   ├── src/                # Cleaning, EDA and model training
│   ├── notebooks/          # Analysis notebooks
│   └── reports/            # EDA figures and findings
├── design/blender/         # Editable 3D farm assets
├── docs/                   # Screenshots and supporting documentation
├── render.yaml             # Deployment configuration
├── .gitignore
└── README.md
```

## Reproduce the analysis and run tests

From the backend directory, install development dependencies and run the backend tests:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

From the project root, regenerate EDA figures and open the notebooks:

```powershell
.\backend\.venv\Scripts\python.exe ml/src/eda.py
.\backend\.venv\Scripts\python.exe -m jupyter notebook
```

Open `ml/notebooks/02_eda.ipynb` for EDA and `03_model.ipynb` for model results. Rebuilding model training data from raw sources requires obtaining the original datasets with appropriate permissions; see the [rebuild and deployment guide](docs/REBUILD_AND_DEPLOY.md).

## Docker and Render deployment

### Backend — Docker Web Service

From the repository root:

```powershell
docker build -t kisan-rahnuma-api -f backend/Dockerfile .
docker run --rm -p 8000:8000 kisan-rahnuma-api
```

Render settings:

| Setting | Value |
| --- | --- |
| Service type | Web Service |
| Runtime | Docker |
| Branch | main |
| Dockerfile | `./backend/Dockerfile` |
| Docker build context | Repository root |
| Health check | `/api/v1/health` |
| `ALLOWED_ORIGINS` | `https://kisan-rahnuma-web.onrender.com` |

### Frontend — Static Site

| Setting | Value |
| --- | --- |
| Service type | Static Site |
| Branch | main |
| Root directory | `frontend` |
| Build command | `npm ci && npm run build` |
| Publish directory | `dist` |
| `VITE_API_URL` | `https://kisan-rahnuma.onrender.com/api/v1` |

The provided `render.yaml` describes both services. Model and cleaned CSV artifacts must be present and readable by the backend for its health status to become ready. Keep private environment files, passwords and API keys out of Git.

## Scope and limitations

- The assistant supports wheat, rice and cotton only.
- It provides educational guidance and possible causes, not a confirmed diagnosis or a substitute for local agricultural extension advice.
- It does not access live weather, market prices or field sensor data.
- Historical datasets may not represent local conditions or all farmer populations.
- Conversation history stays in the current browser profile and app origin. It does not sync between devices; deleting site data can remove it.
- The 3D scene is an original pre-rendered animation, not a live farm feed.
- No database, login system or cloud LLM is required.

## Academic documentation

- [EDA findings](ml/reports/EDA_findings.md)
- [Dataset audit](docs/Dataset_Audit.md)
- [Knowledge base](docs/KNOWLEDGE_BASE.md)
- [Dashboard requirements](docs/DASHBOARD_REQUIREMENTS.md)
- [Viva guide](docs/VIVA_GUIDE.md)
- [Rebuild and deployment instructions](docs/REBUILD_AND_DEPLOY.md)
- [Conversation history design](docs/LOGIN_AND_HISTORY.md)

## Acknowledgements

Developed by **Abu Bakar Ali** as an IDS semester project. Agricultural information and historical datasets are attributed to their respective publishers. The project brings together data cleaning, EDA, machine learning, document retrieval and full-stack development in a practical farmer-focused application.
