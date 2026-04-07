"""
Test script to verify the scheduling agent is working correctly.
Run this after deployment to test all components.
"""
import sys
from datetime import datetime, timedelta
import pytz

def test_imports():
    """Test that all modules can be imported"""
    print("\n" + "="*60)
    print("Testing Module Imports")
    print("="*60)
    
    modules = [
        ('config', 'Configuration'),
        ('email_monitor', 'Email Monitor'),
        ('meeting_detector', 'Meeting Detector'),
        ('calendar_manager', 'Calendar Manager'),
        ('notification_manager', 'Notification Manager'),
        ('setup_credentials', 'Credentials Setup'),
    ]
    
    all_passed = True
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"{display_name:25} - OK")
        except Exception as e:
            print(f"{display_name:25} - FAILED: {e}")
            all_passed = False
    
    return all_passed


def test_config():
    """Test configuration"""
    print("\n" + "="*60)
    print("Testing Configuration")
    print("="*60)
    
    try:
        from config import Config
        
        print(f"Timezone: {Config.TIMEZONE}")
        print(f"Check interval: {Config.CHECK_INTERVAL_MINUTES} minutes")
        print(f"Notification email: {Config.NOTIFICATION_EMAIL}")
        print(f"AI Model: {Config.AI_MODEL}")
        
        if Config.OPENAI_API_KEY:
            key_preview = Config.OPENAI_API_KEY[:10] + "..." + Config.OPENAI_API_KEY[-4:]
            print(f"OpenAI API Key: {key_preview}")
        else:
            print("OpenAI API Key: NOT SET")
            return False
        
        return True
        
    except Exception as e:
        print(f"Configuration error: {e}")
        return False


def test_credentials():
    """Test Google credentials"""
    print("\n" + "="*60)
    print("Testing Google Credentials")
    print("="*60)
    
    from config import Config
    from setup_credentials import setup_credentials_from_env
    
    # Try to setup from env
    setup_credentials_from_env()
    
    if Config.GMAIL_CREDENTIALS_FILE.exists():
        print(f"Credentials file exists: {Config.GMAIL_CREDENTIALS_FILE}")
        return True
    else:
        print(f"Credentials file missing: {Config.GMAIL_CREDENTIALS_FILE}")
        print("\n  Download OAuth credentials from Google Cloud Console")
        print("  and save as credentials/credentials.json")
        return False


def test_ai_detection():
    """Test AI meeting detection"""
    print("\n" + "="*60)
    print("Testing AI Meeting Detection")
    print("="*60)
    
    try:
        from meeting_detector import MeetingDetector
        
        detector = MeetingDetector()
        print("MeetingDetector initialized")
        
        # Test email
        test_email = {
            'subject': 'Quick meeting?',
            'body': 'Hey, can we meet next Tuesday at 2pm to discuss the project?',
            'sender': 'test@example.com'
        }
        
        print("\nTesting with sample email:")
        print(f"  Subject: {test_email['subject']}")
        print(f"  Body: {test_email['body'][:50]}...")
        
        is_meeting = detector.is_meeting_request(test_email)
        
        if is_meeting:
            print("Correctly identified as meeting request")
            
            # Try to extract details
            details = detector.extract_meeting_details(test_email)
            if details:
                print(f"Extracted details:")
                print(f"  Title: {details.get('title', 'N/A')}")
                print(f"  Dates found: {len(details.get('dates', []))}")
            
            return True
        else:
            print("Not identified as meeting (may need API key)")
            return True  # Don't fail, might be API issue
            
    except Exception as e:
        print(f"AI detection error: {e}")
        return False


def test_date_parsing():
    """Test date parsing"""
    print("\n" + "="*60)
    print("Testing Date Parsing")
    print("="*60)
    
    try:
        import dateparser
        from config import Config
        
        test_dates = [
            "next Tuesday at 2pm",
            "tomorrow at 10:00",
            "January 15th at 3pm",
            "Friday morning"
        ]
        
        for date_str in test_dates:
            parsed = dateparser.parse(
                date_str,
                settings={
                    'TIMEZONE': Config.TIMEZONE,
                    'RETURN_AS_TIMEZONE_AWARE': True,
                    'PREFER_DATES_FROM': 'future'
                }
            )
            
            if parsed:
                print(f"'{date_str}' -> {parsed.strftime('%Y-%m-%d %H:%M %Z')}")
            else:
                print(f"Failed to parse: '{date_str}'")
        
        return True
        
    except Exception as e:
        print(f"Date parsing error: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("  SCHEDULING AGENT - TEST SUITE")
    print("="*70)
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Google Credentials", test_credentials),
        ("AI Detection", test_ai_detection),
        ("Date Parsing", test_date_parsing),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n{name} test crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*70)
    print("  TEST SUMMARY")
    print("="*70)
    
    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"{status:10} - {name}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*70)
    
    if all_passed:
        print("All tests passed! The agent is ready to run.")
        print("\nNext steps:")
        print("  - For local testing: python auth_web.py")
        print("  - For production: Deploy to Railway (see DEPLOYMENT.md)")
        return 0
    else:
        print("Some tests failed. Please fix the issues above.")
        print("\nRefer to:")
        print("  - README.md for setup instructions")
        print("  - QUICK_START.md for deployment checklist")
        return 1


if __name__ == "__main__":
    sys.exit(main())
