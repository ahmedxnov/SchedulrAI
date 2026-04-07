"""
Web-based authentication server for remote Google OAuth.
This allows the user to authenticate via a web link without running code locally.
"""
import os
import pickle
from pathlib import Path
from flask import Flask, redirect, request, session, render_template, url_for
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from config import Config
from setup_credentials import setup_credentials_from_env

app = Flask(__name__)
app.secret_key = os.urandom(24)

# OAuth configuration
SCOPES = Config.GMAIL_SCOPES + Config.CALENDAR_SCOPES

def get_flow():
    """Create OAuth flow"""
    flow = Flow.from_client_secrets_file(
        str(Config.GMAIL_CREDENTIALS_FILE),
        scopes=SCOPES,
        redirect_uri=request.url_root + 'oauth2callback'
    )
    return flow


@app.route('/')
def index():
    """Landing page for authentication"""
    if 'credentials' in session:
        return render_template('auth_success.html')
    return render_template('auth_start.html')


@app.route('/authorize')
def authorize():
    """Start the OAuth flow"""
    flow = get_flow()
    
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    session['state'] = state
    return redirect(authorization_url)


@app.route('/oauth2callback')
def oauth2callback():
    """Handle OAuth callback"""
    state = session.get('state')
    
    flow = get_flow()
    flow.fetch_token(authorization_response=request.url)
    
    credentials = flow.credentials
    
    # Save credentials for Gmail
    with open(Config.GMAIL_TOKEN_FILE, 'wb') as token:
        pickle.dump(credentials, token)
    
    # Save credentials for Calendar
    calendar_token = Config.CREDENTIALS_DIR / 'calendar_token.pickle'
    with open(calendar_token, 'wb') as token:
        pickle.dump(credentials, token)
    
    session['credentials'] = True
    
    print("Authentication successful! Tokens saved.")
    print(f"  Gmail token: {Config.GMAIL_TOKEN_FILE}")
    print(f"  Calendar token: {calendar_token}")
    
    return redirect(url_for('success'))


@app.route('/success')
def success():
    """Show success page"""
    return render_template('auth_success.html')


@app.route('/status')
def status():
    """Check authentication status"""
    gmail_token_exists = Config.GMAIL_TOKEN_FILE.exists()
    calendar_token = Config.CREDENTIALS_DIR / 'calendar_token.pickle'
    calendar_token_exists = calendar_token.exists()
    
    return {
        'gmail_authenticated': gmail_token_exists,
        'calendar_authenticated': calendar_token_exists,
        'ready': gmail_token_exists and calendar_token_exists
    }


if __name__ == '__main__':
    # Setup credentials from environment if needed (for cloud deployment)
    setup_credentials_from_env()
    
    print("\n" + "="*60)
    print("  Authentication Server Starting")
    print("="*60)
    print("\nShare this URL with the user:")
    print("  http://localhost:5000")
    print("\nThe user should:")
    print("  1. Open the link")
    print("  2. Click 'Sign in with Google'")
    print("  3. Sign in with their Gmail")
    print("  4. Click 'Allow'")
    print("\nPress Ctrl+C to stop the server after authentication.\n")
    
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG)
