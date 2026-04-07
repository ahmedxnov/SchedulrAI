"""
Calendar integration module.
Handles checking availability and creating events in Google Calendar.
"""
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pytz
from config import Config


class CalendarManager:
    """Manage calendar operations"""
    
    def __init__(self):
        self.service = None
        self.timezone = pytz.timezone(Config.TIMEZONE)
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Calendar API"""
        creds = None
        token_file = Config.CREDENTIALS_DIR / "calendar_token.pickle"
        
        # Load existing credentials
        if token_file.exists():
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not Config.GMAIL_CREDENTIALS_FILE.exists():
                    raise FileNotFoundError(
                        f"Calendar credentials file not found: {Config.GMAIL_CREDENTIALS_FILE}\n"
                        "Please download OAuth 2.0 credentials from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(Config.GMAIL_CREDENTIALS_FILE),
                    Config.CALENDAR_SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials
            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        self.service = build('calendar', 'v3', credentials=creds)
        print("Successfully authenticated with Google Calendar")
    
    def check_availability(self, start_time: datetime, end_time: datetime) -> bool:
        """
        Check if a time slot is available in the calendar
        
        Args:
            start_time: Start datetime
            end_time: End datetime
            
        Returns:
            True if slot is free, False if there's a conflict
        """
        try:
            # Query for events in the time range
            events_result = self.service.events().list(
                calendarId=Config.CALENDAR_ID,
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # If there are any events, the slot is not free
            if events:
                print(f"Conflict found: {len(events)} event(s) during requested time")
                for event in events:
                    event_start = event['start'].get('dateTime', event['start'].get('date'))
                    print(f"  - {event.get('summary', 'No title')} at {event_start}")
                return False
            
            print(f"Time slot is available: {start_time} - {end_time}")
            return True
            
        except HttpError as error:
            print(f"Error checking availability: {error}")
            return False
    
    def create_event(self, title: str, start_time: datetime, duration_minutes: int,
                    location: str = '', description: str = '', attendees: List[str] = None) -> Optional[str]:
        """
        Create a calendar event
        
        Args:
            title: Event title
            start_time: Event start datetime
            duration_minutes: Duration in minutes
            location: Event location or platform
            description: Event description
            attendees: List of attendee email addresses
            
        Returns:
            Event ID if successful, None otherwise
        """
        try:
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            event = {
                'summary': title,
                'location': location,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': Config.TIMEZONE,
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': Config.TIMEZONE,
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1 day before
                        {'method': 'popup', 'minutes': 30},  # 30 minutes before
                    ],
                },
            }
            
            # Add attendees if provided
            if attendees:
                event['attendees'] = [{'email': email} for email in attendees]
            
            created_event = self.service.events().insert(
                calendarId=Config.CALENDAR_ID,
                body=event
            ).execute()
            
            event_id = created_event.get('id')
            event_link = created_event.get('htmlLink')
            
            print(f"Event created: {title}")
            print(f"  Time: {start_time} ({duration_minutes} minutes)")
            print(f"  Link: {event_link}")
            
            return event_id
            
        except HttpError as error:
            print(f"Error creating event: {error}")
            return None
    
    def get_upcoming_events(self, days: int = 7) -> List[Dict]:
        """
        Get upcoming events for the next N days
        
        Args:
            days: Number of days to look ahead
            
        Returns:
            List of event dictionaries
        """
        try:
            now = datetime.now(self.timezone)
            time_max = now + timedelta(days=days)
            
            events_result = self.service.events().list(
                calendarId=Config.CALENDAR_ID,
                timeMin=now.isoformat(),
                timeMax=time_max.isoformat(),
                maxResults=50,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            parsed_events = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                parsed_events.append({
                    'id': event['id'],
                    'title': event.get('summary', 'No title'),
                    'start': start,
                    'location': event.get('location', ''),
                    'description': event.get('description', '')
                })
            
            return parsed_events
            
        except HttpError as error:
            print(f"Error getting upcoming events: {error}")
            return []
    
    def delete_event(self, event_id: str) -> bool:
        """
        Delete a calendar event
        
        Args:
            event_id: Event ID to delete
            
        Returns:
            True if successful
        """
        try:
            self.service.events().delete(
                calendarId=Config.CALENDAR_ID,
                eventId=event_id
            ).execute()
            
            print(f"Event deleted: {event_id}")
            return True
            
        except HttpError as error:
            print(f"Error deleting event: {error}")
            return False
