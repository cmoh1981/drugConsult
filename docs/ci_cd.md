# CI / CD Options

## Option A: GitHub Actions (no local gcloud)
Workflow: `.github/workflows/deploy.yml`

### Required GitHub Secrets
- `GCP_SA_KEY` : Service account JSON
- `DATA_GO_KR_SERVICE_KEY`
- `CLOVA_STUDIO_API_KEY`
- `NCP_API_KEY_ID`
- `NCP_API_KEY`

### Steps
1. Create a Service Account in GCP with roles:
   - Cloud Run Admin
   - Service Account User
   - Cloud Build Editor (optional)
2. Create a JSON key and paste into GitHub Secret `GCP_SA_KEY`
3. Add the other secrets in GitHub repo settings
4. Push to `main` → auto deploy

## Option B: Cloud Build (no local gcloud)
Config: `cloudbuild.yaml`

### Create a Cloud Build trigger (from GCP Console)
1. Cloud Build → Triggers → Connect GitHub repo
2. Set trigger on `main`
3. Use `cloudbuild.yaml`
4. Add substitutions:
   - `_DATA_GO_KR_SERVICE_KEY`
   - `_CLOVA_STUDIO_API_KEY`
   - `_NCP_API_KEY_ID`
   - `_NCP_API_KEY`

### Result
On each push, Cloud Build deploys to Cloud Run.

## Notes
- Avoid committing keys; use secrets/substitutions only.
- Both options work without local `gcloud`.
