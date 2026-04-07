# Quick Deployment Checklist

Use this checklist to deploy the scheduling agent in a reliable way.

## Pre-Deployment

### 1. Get OpenAI API Key
- [ ] Go to https://platform.openai.com
- [ ] Sign in
- [ ] Add a payment method
- [ ] Create an API key
- [ ] Copy the key (starts with `sk-proj-`)
- [ ] Set a monthly usage limit

### 2. Get Google Cloud Credentials
- [ ] Go to https://console.cloud.google.com
- [ ] Create or select a Google Cloud project
- [ ] Enable Gmail API
- [ ] Enable Google Calendar API
- [ ] Configure OAuth consent screen (External)
- [ ] Add the user email as a test user
- [ ] Create OAuth Client ID (Desktop app)
- [ ] Download credentials JSON
- [ ] Save it as `credentials/credentials.json`

### 3. Configure Environment
- [ ] Copy `.env.example` to `.env`
- [ ] Add OpenAI API key
- [ ] Set `NOTIFICATION_EMAIL` to the user email
- [ ] Set timezone (for example `America/Montreal`)

## Local Testing

### Test 1: Validate Setup
```powershell
cd d:\SchedulrAI
python setup.py
```
Expected: all checks pass.

### Test 2: Test Web Authentication
```powershell
python auth_web.py
# Open http://localhost:5000
# Sign in with a test Gmail account
```
Expected: token files are created.

### Test 3: Test Main Agent (Optional)
```powershell
python main.py
# Let it run for one cycle
# Send a test meeting email
```
Expected: meeting request is detected and processed.

## Deploy to Railway

### 1. Push to GitHub
```powershell
cd d:\SchedulrAI
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/scheduling-agent.git
git push -u origin main
```

### 2. Deploy on Railway
- [ ] Go to https://railway.app
- [ ] Sign in with GitHub
- [ ] New Project -> Deploy from GitHub
- [ ] Select your repository
- [ ] Wait for build completion

### 3. Add Environment Variables
Set the following in Railway Variables:

```text
OPENAI_API_KEY=sk-proj-your-actual-key
NOTIFICATION_EMAIL=user-email@gmail.com
AI_MODEL=gpt-4-turbo-preview
TIMEZONE=America/Montreal
CHECK_INTERVAL_MINUTES=5
DEBUG=False
```

For credentials, choose one method.

Method A: JSON variable
```text
GOOGLE_CREDENTIALS_JSON={"installed":{"client_id":"...entire content..."}}
```

Method B: Railway CLI upload
```powershell
railway login
railway link
railway up credentials/
```

### 4. Generate Domain
- [ ] Railway Settings -> Domains
- [ ] Click Generate Domain
- [ ] Copy the generated URL

### 5. Update Google Cloud Redirect URI
- [ ] Go to Google Cloud Console -> APIs and Services -> Credentials
- [ ] Open your OAuth Client ID
- [ ] Add:

```text
https://your-app.up.railway.app/oauth2callback
```

- [ ] Save

## Share Authentication Link

Send this URL to the user:

```text
https://your-app.up.railway.app
```

User steps:
1. Open the link.
2. Click Sign in with Google.
3. Sign in with Gmail.
4. Click Allow.

## Verification

After authentication:
- [ ] Check Railway Logs for `Authentication successful!`
- [ ] Confirm email monitoring starts

Run a test:
- [ ] Send a test meeting request email
- [ ] Wait one polling cycle
- [ ] Confirm notification email is received
- [ ] Confirm event appears in Google Calendar

## Monitor and Maintain

Daily (first week):
- [ ] Check Railway logs for errors
- [ ] Confirm notifications are delivered
- [ ] Verify events are scheduled correctly

Weekly:
- [ ] Check Railway usage
- [ ] Check OpenAI usage
- [ ] Review user feedback

Monthly:
- [ ] Review total cost
- [ ] Update dependencies as needed
- [ ] Tune check interval if needed

## Common Issues

### Redirect URI mismatch
Add the Railway callback URL to OAuth redirect URIs in Google Cloud.

### Credentials not found
Verify `GOOGLE_CREDENTIALS_JSON` or upload `credentials/credentials.json`.

### Authentication works but agent not running
Check Railway logs and confirm `main.py` is running.

### Not detecting meeting emails
Verify the OpenAI key and test with clear meeting-related text.

## Cost Tracking

Typical monthly estimate:
- Railway: $3-5
- OpenAI API: $0.50-2
- Google APIs: usually free within quota

Total: approximately $5-7 per month.

## Need Help

Check in this order:
1. Railway logs
2. This checklist
3. `DEPLOYMENT.md`
4. Google Cloud OAuth settings
