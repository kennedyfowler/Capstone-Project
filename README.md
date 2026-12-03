# Capstone-Project
Workspace Setup & Quickstart
1. Ensure the AWS Lambda function (`needlepoint-api`) has `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` configured in its environment variables and is deployed.
2. Confirm API Gateway (`$default` stage) has routes configured for `GET /canvases`, `GET /canvases/{id}/threads`, and `PATCH /inventory/{id}` with CORS enabled (`GET, PATCH, OPTIONS`).
3. Verify `API_BASE` in `index.html` is set to `https://e2jilhb8yh.execute-api.us-east-1.amazonaws.com` (no trailing slash).
4. Start a local web server in the folder containing `index.html`:
   ```bash
   cd /Users/kennedypesenko/Downloads && python3 -m http.server 8000
5. Open http://localhost:8000 in a web browser.
