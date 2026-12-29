# Rebuild and deployment

## Data and notebook workflow
For normal use nothing needs downloading: cleaned CSVs, model and indexes are included. To reproduce original data preparation, install backend/requirements-dev.txt and check source terms. Download the Kaggle Q&A file from the documented source and save as ml/data/raw/kaggle.csv. The inspected filename was questionsv4.csv. Download the labeled revision in ml/src/download.py only if authorized; save train.parquet as ml/data/raw/kcc.parquet. The sources are distinct and may overlap.

From project root with dev Python environment active:

    python ml/src/prepare_kaggle.py
    python ml/src/clean.py
    python ml/src/train.py
    python ml/src/export_csv.py
    python ml/src/eda.py
    cd backend
    python -m app.rag.ingest
    python -m app.rag.evaluate
    python -m pytest -q

The original model training pipeline is retained. Train only on genuine labels. If sources or parameters change, recompute results; never retain the old evaluation as if it described a new model.

## Git and GitHub
Create your own repo and work through meaningful changes. No fabricated Git history is included. From project root:

    git init -b main
    git add README.md .gitignore .env.example docs ml/src ml/notebooks backend/app backend/tests backend/requirements.txt backend/requirements-dev.txt backend/Dockerfile frontend/src frontend/package.json frontend/package-lock.json frontend/index.html frontend/tsconfig.json frontend/vite.config.ts render.yaml
    git commit -m "Document IDS agriculture assistant"
    git switch -c feature/eda

Edit and test your EDA; commit actual changes, merge/PR. Use Issues and feature branches for genuine work. Ignore private data, model artifacts and raw data. Review rights/privacy before public release.

## Docker local (optional)
Install Docker Desktop. From project root:

    docker build -t kisan-rahnuma-api -f backend/Dockerfile .
    docker run --rm -p 8000:8000 kisan-rahnuma-api

Open http://127.0.0.1:8000/docs. Docker image serves API only; run React development frontend with npm ci and npm run dev. The normal Python local path serves the built frontend. Docker configuration is supplied but Docker engine execution was not verified.

## Render deployment (after reuse/privacy clearance)
The instructor requires separate React Static Site and FastAPI Web Service. Check current plan availability and quotas at https://render.com/pricing and https://render.com/docs/free before publishing. No account actions have been taken; no live URL is claimed.

1. Resolve labeled data/model and source-document reuse rights. Replace with approved data if necessary. Regenerate artifacts and metrics. Approved backend/data and backend/artifacts must be available in the deployment build context; ignored private files do not automatically go to GitHub.
2. Push an authorized tested repository to GitHub. Connect it in Render.
3. Create a Web Service: Docker runtime, root repository, Dockerfile path backend/Dockerfile, Docker context root, health path /api/v1/health. Select a suitable plan. The app binds 0.0.0.0 with Render's PORT.
4. Create Static Site: root frontend, build command npm ci && npm run build, publish directory dist. Set VITE_API_URL to the backend's real URL followed by /api/v1 (placeholder https://YOUR-API.onrender.com/api/v1).
5. Set ALLOWED_ORIGINS on the backend to the frontend's actual HTTPS origin without trailing slash. Redeploy both. Do not use '*'.
6. Verify health, dashboard, prediction and chat from live frontend. render.yaml is the configuration template, not a live deployment.
7. Add actual GitHub, frontend, backend and LinkedIn announcement links to README and teacher submission.
