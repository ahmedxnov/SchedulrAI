"""
Notification module to communicate with the user.
Handles sending notifications and getting user responses.
"""
from typing import Optional, Dict
from datetime import datetime
from email_monitor import EmailMonitor
from config import Config


class NotificationManager:
    """Manage user notifications and responses"""
    
    def __init__(self, email_monitor: EmailMonitor):
        self.email_monitor = email_monitor
    
    def notify_meeting_scheduled(self, meeting_details: Dict, event_id: str):
        """
        Notify user that a meeting has been scheduled
        
        Args:
            meeting_details: Dictionary with meeting information
            event_id: Calendar event ID
        """
        subject = f"Meeting Scheduled: {meeting_details['title']}"
        
        start_time = meeting_details['start_time']
        duration = meeting_details.get('duration', 60)
        location = meeting_details.get('location', 'Not specified')
        sender = meeting_details.get('sender', 'Unknown')
        
        body = f"""Hi! I've automatically scheduled a meeting for you.

Meeting Details:
---------------------------------
    Title: {meeting_details['title']}
    Time: {start_time.strftime('%A, %B %d, %Y at %I:%M %p')}
    Duration: {duration} minutes
    Location: {location}
    With: {sender}

The meeting has been added to your calendar.
Event ID: {event_id}

If you need to make any changes, please let me know!
"""
        
        self.email_monitor.send_email(
            to=Config.NOTIFICATION_EMAIL,
            subject=subject,
            body=body
        )
        
        print(f"Notification sent to {Config.NOTIFICATION_EMAIL}")
    
    def notify_conflict_need_reschedule(self, meeting_details: Dict, conflicting_events: list):
        """
        Notify user about scheduling conflict and request alternative time
        
        Args:
            meeting_details: Dictionary with meeting information
            conflicting_events: List of conflicting calendar events
        """
        subject = f"Scheduling Conflict: {meeting_details['title']}"
        
        proposed_time = meeting_details.get('proposed_times', [None])[0]
        sender = meeting_details.get('sender', 'Unknown')
        
        conflicts_str = "\n".join([
            f"  - {event['title']} at {event['start']}"
            for event in conflicting_events
        ])
        
        body = f"""Hi! I received a meeting request but there's a scheduling conflict.

Meeting Request:
---------------------------------
    From: {sender}
    Subject: {meeting_details.get('original_subject', 'Meeting')}
    Proposed Time: {proposed_time.strftime('%A, %B %d, %Y at %I:%M %p') if proposed_time else 'Not specified'}

Conflicts:
{conflicts_str}

Please reply with your preferred alternative time, and I'll send a rescheduling email.

Example response: "How about Wednesday at 2pm?" or "Friday morning works better"
"""
        
        self.email_monitor.send_email(
            to=Config.NOTIFICATION_EMAIL,
            subject=subject,
            body=body
        )
        
        print(f"Conflict notification sent to {Config.NOTIFICATION_EMAIL}")
    
    def send_reschedule_request(self, original_sender: str, original_subject: str,
                               proposed_time: datetime, duration: int, 
                               thread_id: Optional[str] = None) -> bool:
        """
        Send rescheduling request to meeting organizer
        
        Args:
            original_sender: Email address of meeting organizer
            original_subject: Original meeting subject
            proposed_time: New proposed time
            duration: Meeting duration in minutes
            thread_id: Email thread ID for replies
            
        Returns:
            True if email sent successfully
        """
        subject = f"Re: {original_subject}" if not original_subject.startswith("Re:") else original_subject
        
        end_time = proposed_time + timedelta(minutes=duration)
        
        body = f"""Thank you for the meeting invitation.

Unfortunately, the proposed time doesn't work for my schedule. 

Would you be available at this alternative time instead?

{proposed_time.strftime('%A, %B %d, %Y')}
{proposed_time.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')}

Please let me know if this works for you.

Best regards
"""
        
        success = self.email_monitor.send_email(
            to=original_sender,
            subject=subject,
            body=body,
            thread_id=thread_id
        )
        
        if success:
            print(f"Reschedule request sent to {original_sender}")
        
        return success
    
    def notify_error(self, error_message: str, context: Dict):
        """
        Notify user about an error that occurred
        
        Args:
            error_message: Description of the error
            context: Additional context about when error occurred
        """
        subject = "Scheduling Agent Error"
        
        body = f"""Hi! I encountered an issue while processing a scheduling request.

Error: {error_message}

Context:
{self._format_context(context)}

Please review this manually.
"""
        
        self.email_monitor.send_email(
            to=Config.NOTIFICATION_EMAIL,
            subject=subject,
            body=body
        )
    
    def _format_context(self, context: Dict) -> str:
        """Format context dictionary for email"""
        lines = []
        for key, value in context.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)


from datetime import timedelta  # Add this import at the top
