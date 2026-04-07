"""
Setup script to help configure the scheduling agent.
Run this to validate your setup and test components.
"""
import os
import sys
from pathlib import Path


def print_header(text):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")


def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    version = sys.version_info
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"Python 3.9+ required. You have {version.major}.{version.minor}")
        return False
    
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies...")
    
    required_packages = [
        'google-auth-oauthlib',
        'google-api-python-client',
        'openai',
        'python-dateutil',
        'dateparser',
        'python-dotenv',
        'pytz'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"{package}")
        except ImportError:
            print(f" {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print(f"\n  Missing packages: {', '.join(missing)}")
        print("\nInstall them with:")
        print("  pip install -r requirements.txt")
        return False
    
    return True


def check_env_file():
    """Check if .env file exists and has required variables"""
    print("\nChecking .env configuration...")
    
    env_file = Path('.env')
    
    if not env_file.exists():
        print(".env file not found")
        print("\nCreate it with:")
        print("  copy .env.example .env")
        print("  (then edit .env with your settings)")
        return False
    
    print(".env file exists")
    
    # Check required variables
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = {
        'OPENAI_API_KEY': 'OpenAI API key',
        'NOTIFICATION_EMAIL': 'Notification email address',
    }
    
    missing = []
    for var, description in required_vars.items():
        value = os.getenv(var)
        if not value or value.startswith('your_'):
            print(f"{var} - {description} not set")
            missing.append(var)
        else:
            print(f"{var} - configured")
    
    if missing:
        print(f"\nPlease set these variables in .env:")
        for var in missing:
            print(f"  - {var}")
        return False
    
    return True


def check_credentials():
    """Check if Google credentials file exists"""
    print("\nChecking Google credentials...")
    
    creds_dir = Path('credentials')
    if not creds_dir.exists():
        creds_dir.mkdir()
        print("Created credentials/ directory")
    
    creds_file = creds_dir / 'credentials.json'
    
    if not creds_file.exists():
        print("credentials.json not found")
        print("\nSteps to get credentials:")
        print("  1. Go to https://console.cloud.google.com/")
        print("  2. Create a project")
        print("  3. Enable Gmail API and Google Calendar API")
        print("  4. Create OAuth 2.0 credentials (Desktop app)")
        print("  5. Download and save as credentials/credentials.json")
        return False
    
    print("credentials.json found")
    return True


def test_imports():
    """Test if core modules can be imported"""
    print("\nTesting module imports...")
    
    modules = [
        'config',
        'email_monitor',
        'meeting_detector',
        'calendar_manager',
        'notification_manager'
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"{module}.py")
        except Exception as e:
            print(f"{module}.py - Error: {e}")
            return False
    
    return True


def main():
    """Main setup validation"""
    print_header("Scheduling Agent Setup Validator")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Config", check_env_file),
        ("Google Credentials", check_credentials),
        ("Module Imports", test_imports),
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\nError during {name} check: {e}")
            results.append((name, False))
    
    # Summary
    print_header("Setup Summary")
    
    all_passed = True
    for name, passed in results:
        status = "PASSED" if passed else "FAILED"
        print(f"{status:12} - {name}")
        if not passed:
            all_passed = False
    
    print()
    
    if all_passed:
        print("All checks passed! You're ready to run the agent.")
        print("\nStart the agent with:")
        print("  python main.py")
    else:
        print("Some checks failed. Please fix the issues above.")
        print("\nRefer to README.md for detailed setup instructions.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
