"""
Helper script to setup credentials from environment variables.
This is useful for cloud deployment where credentials can't be uploaded as files.
"""
import os
import json
from pathlib import Path
from config import Config


def setup_credentials_from_env():
    """Create credentials.json from environment variable if it exists"""
    
    # Check if credentials already exist as a file
    if Config.GMAIL_CREDENTIALS_FILE.exists():
        print(f"Credentials file already exists: {Config.GMAIL_CREDENTIALS_FILE}")
        return True
    
    # Try to get credentials from environment variable
    creds_json = os.getenv('GOOGLE_CREDENTIALS_JSON')
    
    if not creds_json:
        print("No GOOGLE_CREDENTIALS_JSON environment variable found")
        print("   Assuming credentials.json file will be provided manually")
        return False
    
    try:
        # Parse JSON to validate
        credentials_data = json.loads(creds_json)
        
        # Ensure credentials directory exists
        Config.CREDENTIALS_DIR.mkdir(exist_ok=True)
        
        # Write to file
        with open(Config.GMAIL_CREDENTIALS_FILE, 'w') as f:
            json.dump(credentials_data, f, indent=2)
        
        print(f"Created credentials file from environment variable")
        print(f"  Location: {Config.GMAIL_CREDENTIALS_FILE}")
        return True
        
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in GOOGLE_CREDENTIALS_JSON environment variable")
        print(f"   {e}")
        return False
    except Exception as e:
        print(f"Error setting up credentials: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  Setting up Google credentials...")
    print("="*60 + "\n")
    
    success = setup_credentials_from_env()
    
    if success:
        print("\nCredentials setup complete!")
    else:
        print("\n Please provide credentials manually")
        print(f"   Place credentials.json in: {Config.CREDENTIALS_DIR}")
