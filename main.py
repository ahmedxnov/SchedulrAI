"""
Main scheduling agent.
Orchestrates email monitoring, meeting detection, calendar checking, and scheduling.
"""
import time
from datetime import datetime, timedelta
from typing import Dict, List
import pytz

from config import Config
from setup_credentials import setup_credentials_from_env
from email_monitor import EmailMonitor
from meeting_detector import MeetingDetector
from calendar_manager import CalendarManager
from notification_manager import NotificationManager


class SchedulingAgent:
    """Main scheduling agent that coordinates all components"""
    
    def __init__(self):
        print("Initializing Scheduling Agent...")
        
        # Validate configuration
        Config.validate()
        
        # Initialize components
        self.email_monitor = EmailMonitor()
        self.meeting_detector = MeetingDetector()
        self.calendar_manager = CalendarManager()
        self.notification_manager = NotificationManager(self.email_monitor)
        self.timezone = pytz.timezone(Config.TIMEZONE)
        
        print("Scheduling Agent initialized successfully\n")
    
    def run(self):
        """Main loop to monitor and process emails"""
        print(f"Starting email monitoring (checking every {Config.CHECK_INTERVAL_MINUTES} minutes)...")
        print(f"Monitoring email for: {Config.NOTIFICATION_EMAIL}")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                self.check_and_process_emails()
                
                # Wait before next check
                print(f"\nWaiting {Config.CHECK_INTERVAL_MINUTES} minutes until next check...")
                time.sleep(Config.CHECK_INTERVAL_MINUTES * 60)
                
        except KeyboardInterrupt:
            print("\n\nScheduling Agent stopped by user")
    
    def check_and_process_emails(self):
        """Check for new emails and process meeting requests"""
        print(f"\n{'='*60}")
        print(f"Checking for new emails at {datetime.now().strftime('%Y-%m-%d %I:%M:%S %p')}")
        print(f"{'='*60}\n")
        
        # Get unread emails
        emails = self.email_monitor.get_unread_emails(max_results=20)
        
        if not emails:
            print("No new unread emails")
            return
        
        print(f"Found {len(emails)} unread email(s)")
        
        # Process each email
        for email in emails:
            print(f"\nProcessing email: {email['subject'][:50]}...")
            
            # Check if it's a meeting request
            if self.meeting_detector.is_meeting_request(email):
                print("  Detected as meeting request")
                self.process_meeting_request(email)
            else:
                print("  Not a meeting request, skipping")
            
            # Mark as read (we've processed it)
            self.email_monitor.mark_as_read(email['id'])
    
    def process_meeting_request(self, email: Dict):
        """
        Process a meeting request email
        
        Args:
            email: Email dictionary
        """
        try:
            # Extract meeting details
            meeting_details = self.meeting_detector.extract_meeting_details(email)
            
            if not meeting_details:
                print("  Could not extract meeting details")
                self.notification_manager.notify_error(
                    "Failed to extract meeting details",
                    {'subject': email['subject'], 'sender': email['sender']}
                )
                return
            
            print(f"  Title: {meeting_details['title']}")
            print(f"  From: {meeting_details['sender']}")
            
            # Check if dates were extracted
            proposed_dates = meeting_details.get('dates', [])
            
            if not proposed_dates:
                print("  No specific dates mentioned, notifying user")
                self.notification_manager.notify_error(
                    "No specific date/time found in email",
                    {
                        'subject': email['subject'],
                        'sender': email['sender'],
                        'body_preview': email['body'][:200]
                    }
                )
                return
            
            # Try to find an available time slot
            meeting_scheduled = False
            
            for proposed_date in proposed_dates:
                print(f"  Checking: {proposed_date.strftime('%Y-%m-%d %I:%M %p')}")
                
                duration = meeting_details.get('duration', 60)
                end_time = proposed_date + timedelta(minutes=duration)
                
                # Check availability
                is_available = self.calendar_manager.check_availability(
                    proposed_date, 
                    end_time
                )
                
                if is_available:
                    # Schedule the meeting
                    event_id = self.calendar_manager.create_event(
                        title=meeting_details['title'],
                        start_time=proposed_date,
                        duration_minutes=duration,
                        location=meeting_details.get('location', ''),
                        description=f"From: {meeting_details['sender']}\n\n{meeting_details.get('context', '')}",
                        attendees=[self._extract_email(meeting_details['sender'])]
                    )
                    
                    if event_id:
                        # Notify user of successful scheduling
                        meeting_details['start_time'] = proposed_date
                        self.notification_manager.notify_meeting_scheduled(
                            meeting_details,
                            event_id
                        )
                        meeting_scheduled = True
                        break
            
            if not meeting_scheduled:
                # All proposed times have conflicts
                print("  All proposed times have conflicts")
                
                # Get conflicting events for context
                conflicting_events = []
                for proposed_date in proposed_dates[:3]:  # Show up to 3 conflicts
                    duration = meeting_details.get('duration', 60)
                    end_time = proposed_date + timedelta(minutes=duration)
                    
                    # Get events during this time
                    events = self.calendar_manager.service.events().list(
                        calendarId=Config.CALENDAR_ID,
                        timeMin=proposed_date.isoformat(),
                        timeMax=end_time.isoformat(),
                        singleEvents=True
                    ).execute().get('items', [])
                    
                    for event in events:
                        conflicting_events.append({
                            'title': event.get('summary', 'Busy'),
                            'start': event['start'].get('dateTime', event['start'].get('date'))
                        })
                
                meeting_details['proposed_times'] = proposed_dates
                meeting_details['email_id'] = email['id']
                meeting_details['thread_id'] = email.get('thread_id')
                
                self.notification_manager.notify_conflict_need_reschedule(
                    meeting_details,
                    conflicting_events
                )
        
        except Exception as e:
            print(f"  Error processing meeting: {e}")
            self.notification_manager.notify_error(
                str(e),
                {'subject': email.get('subject'), 'sender': email.get('sender')}
            )
    
    def _extract_email(self, sender: str) -> str:
        """Extract email address from sender string"""
        import re
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', sender)
        return match.group(0) if match else sender


def main():
    """Main entry point"""
    try:# Setup credentials from environment if needed (for cloud deployment)
        setup_credentials_from_env()
        
        
        agent = SchedulingAgent()
        agent.run()
    except Exception as e:
        print(f"\n Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
