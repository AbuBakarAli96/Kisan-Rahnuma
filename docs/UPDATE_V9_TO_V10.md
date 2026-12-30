# Upgrade V9 to V10 — Windows

This overlay contains only added or modified source files, documentation and original 3D artwork. It does not include or modify the existing backend, training models or CSV datasets. This overlay assumes the V9 source version is already in your local clone.

1. Stop the server.
2. Check that your local Git changes are committed or backed up.
3. Extract the update ZIP directly into the existing repository root, replacing matching files.
4. Delete the obsolete V9 photo if it exists (the V10 code no longer uses it). From the repository root: `Remove-Item .\frontend\src\assets\punjab-field.png -ErrorAction SilentlyContinue`.
5. From the frontend directory run `npm.cmd run build`. No new Node dependencies; use `npm.cmd ci` only if node_modules is missing.
6. From the backend directory start the existing API: `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000`.
7. Open http://127.0.0.1:8000, ask a question, click New conversation, and reopen the previous case from Conversations. Then refresh the page to confirm persistence.

Browser data is not part of the ZIP or Git repository: old V9 chats were not recorded, and cannot be recovered by installing V10. No login or account changes are included.
