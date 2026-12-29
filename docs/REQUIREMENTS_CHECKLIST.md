# Teacher checklist — V8
| Requirement | Implemented evidence |
|---|---|
| Real Kaggle dataset | prepare_kaggle.py; actual file inspection and 7,949 derived rows |
| Data cleaning/data dictionary | clean.py, prepare_kaggle.py, Dataset_Audit.md, metadata, README |
| EDA with 8–10 visuals | 02_eda.ipynb, eda.py, 10 saved plots |
| Dashboard | Collapsible Project dashboard: Overview, EDA, Explore, live data, dataset/crop/type/state filters, search/sort/paging |
| Basic scikit-learn ML | TF-IDF + Logistic Regression, baseline, train/val/test, report, confusion matrix |
| RAG | LangChain splitter + lexical TF-IDF + FAISS; extracts and source-linked actions; no generative LLM (confirm teacher acceptance) |
| React/FastAPI | Built frontend and editable source, local API |
| Tests | pytest and browser smoke results |
| Docker | Backend Dockerfile (engine not tested) |
| GitHub | .gitignore and instructions; actual account, repo and commits still needed |
| Render | render.yaml and instructions; no live URL, permission/privacy review first |
| LinkedIn/viva | README, VIVA_GUIDE; final links still to be created |
