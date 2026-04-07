# Web Authentication and Cloud Deployment Guide

This guide explains how to deploy the scheduling agent to Railway and complete user authentication remotely through a web link.

## Overview

Goal:
1. Deploy the project to Railway.
2. Share a secure authentication URL with the user.
3. Complete OAuth for Gmail and Calendar access.
4. Run the agent continuously in the cloud.

## Part 1: Local Validation (Recommended)

### Step 1: Run the Authentication Server Locally

```powershell
cd d:\SchedulrAI
python auth_web.py
```

Expected console output includes a localhost URL.

### Step 2: Test Authentication Flow

- Open `http://localhost:5000`
- Click Sign in with Google
- Complete OAuth consent

Optional remote test with ngrok:

```powershell
ngrok http 5000
```

### Step 3: Confirm Token Files

```powershell
dir d:\SchedulrAI\credentials\
```

Expected files:
- `credentials.json`
- `token.json` (created after auth)
- `calendar_token.pickle` (created after auth)

## Part 2: Deploy to Railway

### Prerequisites

- GitHub account
- Railway account
- Google Cloud OAuth credentials

### Step 1: Push Project to GitHub

```powershell
cd d:\SchedulrAI
git init
git add .
git commit -m "Initial commit - Scheduling Agent"
git branch -M main
git remote add origin https://github.com/yourusername/scheduling-agent.git
git push -u origin main
```

### Step 2: Create Railway Project

1. Go to https://railway.app
2. Create a new project
3. Choose Deploy from GitHub repository
4. Select your repository

### Step 3: Add Credentials

Preferred method: environment variable

1. Railway dashboard -> Variables
2. Add `GOOGLE_CREDENTIALS_JSON`
3. Paste full contents of `credentials/credentials.json`

Alternative method: CLI upload

```powershell
npm i -g @railway/cli
railway login
railway link
railway up credentials/
```

### Step 4: Add Runtime Environment Variables

```text
OPENAI_API_KEY=sk-proj-your-key-here
NOTIFICATION_EMAIL=user-email@gmail.com
AI_MODEL=gpt-4-turbo-preview
TIMEZONE=America/Montreal
CHECK_INTERVAL_MINUTES=5
DEBUG=False
```

### Step 5: Generate Public Domain

1. Railway dashboard -> Settings -> Domains
2. Generate domain
3. Copy URL, for example `https://your-app.up.railway.app`

### Step 6: Update Google OAuth Redirect URI

In Google Cloud Console, add:

```text
https://your-app.up.railway.app/oauth2callback
```

Save the OAuth client settings.

### Step 7: Share Authentication Link

Share this URL with the user:

```text
https://your-app.up.railway.app
```

User flow:
1. Open the link.
2. Click Sign in with Google.
3. Sign in with Gmail.
4. Click Allow.
5. Close the success page.

### Step 8: Verify Production Readiness

1. Open Railway logs and confirm authentication success.
2. Confirm monitoring loop has started.
3. Send a test meeting request email.
4. Confirm calendar event creation or conflict notification.

## Part 3: Runtime Modes

### Mode 1: Authentication-only hosting
- Host `auth_web.py` on Railway
- Run `main.py` elsewhere

### Mode 2: Full cloud hosting (recommended)
- Host both authentication and worker processes on Railway

Use this `Procfile` configuration:

```text
web: python auth_web.py
worker: python main.py
```

## Cost Estimate

- Railway: about $3-5/month
- OpenAI API: about $0.50-2/month depending on volume
- Google APIs: usually free within quota

Estimated total: approximately $5-7/month.

## Troubleshooting

### Redirect URI mismatch
Ensure the exact Railway callback URL is configured in Google Cloud OAuth settings.

### Credentials file not found
Verify `GOOGLE_CREDENTIALS_JSON` or uploaded credentials folder.

### OAuth completes but app errors
Check Railway logs and validate all required environment variables.

### Agent not monitoring emails
Verify the worker process is running and healthy.

## Security Notes

- Store API keys and credentials only in secure environment variables.
- Do not commit tokens or secrets to Git.
- User access can be revoked from Google Account permissions.
- Use HTTPS endpoints only.

## Next Steps

1. Monitor logs daily during the first week.
2. Validate notification quality with real emails.
3. Adjust polling interval for cost/performance balance.
4. Consider adding a status dashboard.
