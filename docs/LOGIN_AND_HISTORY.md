# Conversation history and future login

## V10: no account required
1. The user submits a query. React creates a unique conversation ID if no conversation is active.
2. The query is stored in browser localStorage as JSON. The existing API receives only the current query and the relevant crop/context.
3. The sourced answer is added to that chat and saved again.
4. New conversation creates a blank welcome screen; the previous chat remains in the sidebar.
5. Selecting a saved chat restores its messages, source citations, selected crop and previous question.
6. Reload restores the previous active conversation on the same browser origin. Delete or Clear all removes the local records after confirmation.

The backend does not store the farmer's conversation. Data remains in that browser profile; other people using the profile can see it. Use Clear all before sharing a browser. Private browsing and clearing site data can erase it. A change from localhost:5173 to 127.0.0.1:8000, for example, means a different browser storage origin. Browser storage quotas apply; the app displays a warning when storage writes fail. Saved records are not automatically uploaded to a future user account.

## Future login: optional, not implemented

Login is straightforward to explain, but secure multi-user account management needs a trusted identity layer and server-side authorization. Recommended approach for a deployed application:

- Use a managed identity service (e.g. an authentication provider offering email verification, sign-in and password reset) rather than building password storage in CSV or implementing security from scratch.
- Add optional sign-in/sign-up, logout, password recovery and email verification screens. Guest chat remains available.
- The provider authenticates the user; FastAPI verifies tokens/signatures and authorization on protected endpoints.
- For history across devices, store conversation and message records in a managed data store scoped by the authenticated user ID. Every read/write/delete checks record ownership server-side. A minimal model: User ID; Conversation ID, title, timestamps; Message ID, conversation ID, role, text and source metadata.
- Explicitly ask a signed-in user whether to import any local guest history. Never silently attach a shared-browser history to the first account that signs in.
- Handle secure session expiry, logout, cross-user isolation, deletion/export and retention, validation, rate limits, and HTTPS. Keep secret keys out of frontend code and GitHub.
- A database is not required for local guest history and CSV/Pandas can remain the agricultural data source. A persistent account-scoped datastore is recommended for safe, reliable cross-device chat storage. Avoid storing plaintext passwords or shared account data in CSV.
- Login and synced history are optional future work; no account system is included in V10.
