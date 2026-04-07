"""
AI-powered module to analyze emails and detect meeting scheduling requests.
"""
import re
from typing import Dict, Optional, List
from datetime import datetime
import dateparser
from openai import OpenAI
from config import Config


class MeetingDetector:
    """Detect and extract meeting information from emails using AI"""
    
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
    
    def is_meeting_request(self, email: Dict) -> bool:
        """
        Determine if an email is a meeting scheduling request
        
        Args:
            email: Email dictionary with subject and body
            
        Returns:
            True if email is a meeting request
        """
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        # Quick keyword check first
        meeting_keywords = [
            'meeting', 'schedule', 'appointment', 'catch up', 'call',
            'coffee', 'lunch', 'dinner', 'video call', 'zoom', 'teams',
            'meet', 'available', 'free time', 'calendar'
        ]
        
        has_keywords = any(keyword in subject or keyword in body for keyword in meeting_keywords)
        
        if not has_keywords:
            return False
        
        # Use AI for more sophisticated detection
        try:
            prompt = f"""Analyze this email and determine if it's a meeting scheduling request.
            
Subject: {email.get('subject')}
Body: {email.get('body')[:1000]}

Is this a meeting scheduling request? Answer with ONLY 'yes' or 'no' and a brief reason.
"""
            
            response = self.client.chat.completions.create(
                model=Config.AI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an email classification assistant. Determine if emails are meeting scheduling requests."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,
                temperature=0
            )
            
            answer = response.choices[0].message.content.lower()
            return 'yes' in answer
            
        except Exception as e:
            print(f"AI detection error: {e}")
            # Fall back to keyword matching
            return has_keywords
    
    def extract_meeting_details(self, email: Dict) -> Optional[Dict]:
        """
        Extract meeting details from email using AI
        
        Args:
            email: Email dictionary
            
        Returns:
            Dictionary with meeting details (title, date, time, duration, location)
        """
        try:
            prompt = f"""Extract meeting details from this email. Return a structured response.

Subject: {email.get('subject')}
From: {email.get('sender')}
Body: {email.get('body')[:2000]}

Extract and return ONLY:
1. Meeting title/purpose
2. Proposed date(s) and time(s) in ISO format
3. Duration (if mentioned)
4. Location or platform (Zoom, Teams, in-person, etc.)
5. Any additional context

Format your response as:
Title: [title]
Dates: [comma-separated dates in YYYY-MM-DD HH:MM format]
Duration: [duration in minutes]
Location: [location]
Context: [any other relevant info]
"""
            
            response = self.client.chat.completions.create(
                model=Config.AI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a meeting extraction assistant. Extract structured meeting information from emails."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0
            )
            
            extracted_text = response.choices[0].message.content
            details = self._parse_extracted_details(extracted_text, email)
            
            return details
            
        except Exception as e:
            print(f"Error extracting meeting details: {e}")
            return None
    
    def _parse_extracted_details(self, text: str, email: Dict) -> Dict:
        """Parse AI-extracted text into structured dictionary"""
        details = {
            'title': '',
            'dates': [],
            'duration': 60,  # default 60 minutes
            'location': '',
            'context': '',
            'sender': email.get('sender', ''),
            'original_subject': email.get('subject', '')
        }
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            
            if line.startswith('Title:'):
                details['title'] = line.replace('Title:', '').strip()
            
            elif line.startswith('Dates:'):
                date_str = line.replace('Dates:', '').strip()
                details['dates'] = self._parse_dates(date_str)
            
            elif line.startswith('Duration:'):
                duration_str = line.replace('Duration:', '').strip()
                duration_match = re.search(r'(\d+)', duration_str)
                if duration_match:
                    details['duration'] = int(duration_match.group(1))
            
            elif line.startswith('Location:'):
                details['location'] = line.replace('Location:', '').strip()
            
            elif line.startswith('Context:'):
                details['context'] = line.replace('Context:', '').strip()
        
        # If no title extracted, use subject
        if not details['title']:
            details['title'] = email.get('subject', 'Meeting')
        
        return details
    
    def _parse_dates(self, date_str: str) -> List[datetime]:
        """Parse date string into datetime objects"""
        dates = []
        
        # Split by common separators
        date_parts = re.split(r',|;|\|', date_str)
        
        for part in date_parts:
            part = part.strip()
            if not part or part.lower() in ['none', 'not mentioned', 'n/a']:
                continue
            
            # Try to parse the date
            parsed_date = dateparser.parse(
                part,
                settings={
                    'TIMEZONE': Config.TIMEZONE,
                    'RETURN_AS_TIMEZONE_AWARE': True,
                    'PREFER_DATES_FROM': 'future'
                }
            )
            
            if parsed_date:
                dates.append(parsed_date)
        
        return dates
