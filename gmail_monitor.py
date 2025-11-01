"""Gmail monitoring service to detect calendar invitations from Cirro."""

import logging
import base64
import re
from email.mime.text import MIMEText
from googleapiclient.errors import HttpError

import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class GmailMonitor:
    """Monitors Gmail for calendar invitations from Cirro."""
    
    def __init__(self, gmail_service):
        self.service = gmail_service
    
    def _matches_cirro_pattern(self, sender):
        """Check if sender email matches any Cirro pattern."""
        sender_lower = sender.lower()
        for pattern in config.CIRRO_SENDER_PATTERNS:
            pattern_clean = pattern.strip().lower()
            if pattern_clean in sender_lower:
                return True
        return False
    
    def get_unread_invitations(self):
        """
        Fetch unread emails from Cirro that contain calendar invitations.
        
        Returns:
            list: List of dictionaries containing invitation details
        """
        invitations = []
        
        try:
            # Search for unread messages
            query = 'is:unread'
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=config.MAX_EMAILS_TO_CHECK
            ).execute()
            
            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} unread messages")
            
            for message in messages:
                msg_id = message['id']
                msg = self.service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()
                
                # Extract headers
                headers = msg['payload']['headers']
                sender = self._get_header_value(headers, 'From')
                subject = self._get_header_value(headers, 'Subject')
                
                # Check if from Cirro
                if not self._matches_cirro_pattern(sender):
                    continue
                
                logger.info(f"Processing email from {sender}: {subject}")
                
                # Check if it's a calendar invitation
                invitation_data = self._extract_invitation_data(msg)
                
                if invitation_data:
                    invitation_data['message_id'] = msg_id
                    invitation_data['sender'] = sender
                    invitation_data['subject'] = subject
                    invitations.append(invitation_data)
                    logger.info(f"Found calendar invitation: {subject}")
        
        except HttpError as error:
            logger.error(f"Error fetching emails: {error}")
            raise
        
        return invitations
    
    def _get_header_value(self, headers, name):
        """Extract header value by name."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return ''
    
    def _extract_invitation_data(self, message):
        """
        Extract calendar invitation data from email message.
        
        Returns:
            dict: Invitation data including event_id and calendar_id, or None
        """
        payload = message['payload']
        
        # Check for calendar invitation MIME type
        mime_type = payload.get('mimeType', '')
        
        # Look for text/calendar part or ICS attachment
        invitation_data = None
        
        if 'parts' in payload:
            for part in payload['parts']:
                part_mime = part.get('mimeType', '')
                
                # Check for calendar invitation
                if 'text/calendar' in part_mime or 'application/ics' in part_mime:
                    invitation_data = self._parse_calendar_part(part)
                    if invitation_data:
                        return invitation_data
                
                # Check nested parts (multipart messages)
                if 'parts' in part:
                    for subpart in part['parts']:
                        subpart_mime = subpart.get('mimeType', '')
                        if 'text/calendar' in subpart_mime or 'application/ics' in subpart_mime:
                            invitation_data = self._parse_calendar_part(subpart)
                            if invitation_data:
                                return invitation_data
        
        # Also check the body for calendar data
        if not invitation_data and 'body' in payload:
            body_data = payload['body'].get('data', '')
            if body_data:
                invitation_data = self._parse_calendar_data(body_data)
        
        return invitation_data
    
    def _parse_calendar_part(self, part):
        """Parse calendar data from message part."""
        if 'body' in part and 'data' in part['body']:
            data = part['body']['data']
            return self._parse_calendar_data(data)
        return None
    
    def _parse_calendar_data(self, data):
        """
        Parse ICS calendar data to extract event information.
        
        Returns:
            dict: Contains event_id and calendar_id if found
        """
        try:
            # Decode base64 data
            decoded = base64.urlsafe_b64decode(data).decode('utf-8')
            
            # Look for UID (event ID) in ICS format
            uid_match = re.search(r'UID:([^\s\r\n]+)', decoded)
            
            if uid_match:
                event_id = uid_match.group(1).strip()
                
                # For Google Calendar events, extract the actual event ID
                # Google Calendar UIDs often look like: eventid@google.com
                if '@google.com' in event_id:
                    event_id = event_id.split('@')[0]
                
                return {
                    'event_id': event_id,
                    'calendar_id': 'primary',  # Default to primary calendar
                    'raw_ics': decoded
                }
        
        except Exception as e:
            logger.debug(f"Could not parse calendar data: {e}")
        
        return None
    
    def mark_as_read(self, message_id):
        """Mark a message as read."""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            logger.info(f"Marked message {message_id} as read")
        except HttpError as error:
            logger.error(f"Error marking message as read: {error}")
