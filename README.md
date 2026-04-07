# Email Scheduling Agent

An AI-powered scheduling agent that automatically manages meeting requests from emails. The agent monitors your inbox, detects meeting requests, checks calendar availability, and schedules meetings automatically or requests rescheduling when conflicts exist.

## **Quick Start**

**For complete deployment:** See [QUICK_START.md](QUICK_START.md) - Step-by-step checklist

**For cloud deployment:** See [DEPLOYMENT.md](DEPLOYMENT.md) - Deploy to Railway with web authentication

**For end users:** See [QUICK_START.md](QUICK_START.md) - Simple step-by-step guide

---

## Features

- **Automatic Email Monitoring**: Continuously monitors inbox for new meeting requests
- **AI-Powered Detection**: Uses GPT-4 to intelligently identify meeting scheduling emails
- **Smart Date Extraction**: Extracts dates and times from natural language
- **Calendar Integration**: Checks Google Calendar availability automatically
- **Auto-Scheduling**: Schedules meetings when calendar is free
- **Conflict Management**: Notifies user and handles rescheduling for conflicts
- **Email Responses**: Automatically sends rescheduling requests

## How It Works

1. **Email Arrives** -> Agent monitors inbox every 5 minutes (configurable)
2. **Detection** -> AI analyzes if email is a meeting request
3. **Extract Details** -> Extracts meeting title, date, time, location
4. **Check Calendar** -> Verifies availability in Google Calendar
5. **Auto-Schedule** -> If free, creates calendar event and notifies you
6. **Handle Conflicts** -> If busy, requests your preferred alternative time
7. **Reschedule** -> Sends rescheduling email on your behalf

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- Gmail account with API access enabled
- Google Calendar
- OpenAI API key

### Step 1: Install Dependencies

```powershell
# Create virtual environment (recommended)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install required packages
pip install -r requirements.txt
```

### Step 2: Set Up Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the following APIs:
   - Gmail API
   - Google Calendar API
4. Create OAuth 2.0 credentials:
   - Go to "Credentials" -> "Create Credentials" -> "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the credentials JSON file
5. Save the downloaded file as `credentials/credentials.json`

### Step 3: Get OpenAI API Key

1. Sign up at [OpenAI](https://platform.openai.com/)
2. Generate an API key from the API section
3. Copy your API key

### Step 4: Configure Environment

1. Copy the example environment file:
```powershell
copy .env.example .env
```

2. Edit `.env` and fill in your details:
```ini
# Email Configuration
EMAIL_PROVIDER=gmail
GMAIL_CREDENTIALS_FILE=credentials.json
GMAIL_TOKEN_FILE=token.json

# Calendar Configuration
CALENDAR_PROVIDER=google
CALENDAR_ID=primary

# AI Configuration
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
AI_MODEL=gpt-4-turbo-preview

# Notification Configuration
NOTIFICATION_EMAIL=user-email@gmail.com
NOTIFICATION_METHOD=email

# Application Settings
CHECK_INTERVAL_MINUTES=5
TIMEZONE=America/New_York
DEBUG=False
```

### Step 5: First Run & Authentication

```powershell
python main.py
```

On first run, the agent will:
1. Open a browser for Google authentication
2. Ask for permissions to access Gmail and Calendar
3. Save authentication tokens for future use

## Usage

### Start the Agent

```powershell
python main.py
```

The agent will run continuously and:
- Check for new emails every 5 minutes (configurable)
- Process meeting requests automatically
- Send notifications to the configured email

### Stop the Agent

Press `Ctrl+C` to stop the agent gracefully.

## Configuration Options

Edit `.env` to customize:

| Setting | Description | Default |
|---------|-------------|---------|
| `CHECK_INTERVAL_MINUTES` | How often to check emails | 5 |
| `TIMEZONE` | Your timezone | America/New_York |
| `NOTIFICATION_EMAIL` | Where to send notifications | - |
| `AI_MODEL` | OpenAI model to use | gpt-4-turbo-preview |
| `DEBUG` | Enable debug logging | False |

## Examples

### Example 1: Auto-Scheduling

**Incoming Email:**
```
Subject: Coffee catch-up?
From: john@example.com

Hey! Would love to catch up over coffee. 
Are you free next Tuesday at 2pm?
```

**Agent Action:**
- Detects meeting request
- Extracts: Tuesday 2pm, 60min duration
- Checks calendar -> Free
- Creates calendar event
- Sends notification: "Meeting scheduled!"

### Example 2: Conflict Handling

**Incoming Email:**
```
Subject: Team Sync
From: boss@company.com

Let's sync up Thursday at 10am for 30 minutes.
```

**Agent Action:**
- Detects meeting request
- Extracts: Thursday 10am, 30min
- Checks calendar -> Conflict!
- Sends notification: "Conflict detected, please suggest alternative"
- You reply: "Friday at 3pm works better"
- Agent sends rescheduling email to boss@company.com

## Project Structure

```text
SchedulrAI/
|-- credentials/
|   |-- credentials.json       # Google OAuth credentials
|   |-- token.json             # Gmail auth token (created after auth)
|   `-- calendar_token.pickle  # Calendar auth token (created after auth)
|-- logs/                      # Application logs
|-- main.py                    # Main entry point
|-- config.py                  # Configuration management
|-- email_monitor.py           # Email monitoring and sending
|-- meeting_detector.py        # AI meeting detection
|-- calendar_manager.py        # Calendar operations
|-- notification_manager.py    # User notifications
|-- requirements.txt           # Python dependencies
|-- .env                       # Environment variables (create from .env.example)
|-- .env.example               # Environment template
|-- .gitignore                 # Git ignore rules
`-- README.md                  # This file
```

## Troubleshooting

### "Gmail credentials file not found"
- Make sure you downloaded OAuth credentials from Google Cloud Console
- Save as `credentials/credentials.json`

### "OPENAI_API_KEY is not set"
- Add your OpenAI API key to `.env` file
- Get key from https://platform.openai.com/api-keys

### "No new unread emails" but you sent a test
- Wait for the next check interval (default 5 minutes)
- Or reduce `CHECK_INTERVAL_MINUTES` in `.env`

### Authentication browser doesn't open
- Check firewall settings
- Try running on a different port
- Manually authenticate by following the console URL

## Security Notes

- Never commit `.env`, `credentials.json`, or token files to Git
- Keep your OpenAI API key private
- Tokens are stored locally in `credentials/` folder
- Review emails before agent sends rescheduling requests (future feature)

## Future Enhancements

- [ ] Support for Microsoft Outlook/Office 365
- [ ] Multi-timezone support
- [ ] Customizable email templates
- [ ] Web dashboard for management
- [ ] SMS notifications
- [ ] Meeting priority levels
- [ ] Automatic response approval workflow

## License

MIT License - feel free to use and modify!

## Support

For issues or questions, please check:
1. This README
2. `.env.example` for configuration
3. Console output for error messages

---

Made for efficient scheduling
