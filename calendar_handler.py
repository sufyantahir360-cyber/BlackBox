"""Calendar handler for accepting invitations."""

import logging
from googleapiclient.errors import HttpError

import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class CalendarHandler:
    """Handles calendar operations including accepting invitations."""
    
    def __init__(self, calendar_service):
        self.service = calendar_service
    
    def accept_invitation(self, event_id, calendar_id='primary'):
        """
        Accept a calendar invitation by updating the attendee status.
        
        Args:
            event_id: The event ID from the invitation
            calendar_id: The calendar ID (default: 'primary')
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # First, try to get the event
            event = self.service.events().get(
                calendarId=calendar_id,
                eventId=event_id
            ).execute()
            
            logger.info(f"Found event: {event.get('summary', 'No title')}")
            
            # Find the current user's attendee entry
            attendees = event.get('attendees', [])
            user_email = self._get_user_email()
            
            updated = False
            for attendee in attendees:
                if attendee.get('email', '').lower() == user_email.lower():
                    # Update response status to accepted
                    attendee['responseStatus'] = 'accepted'
                    updated = True
                    logger.info(f"Updated attendee status for {user_email}")
                    break
            
            if not updated:
                logger.warning(f"User {user_email} not found in attendees list")
                # Add user as accepted attendee
                attendees.append({
                    'email': user_email,
                    'responseStatus': 'accepted'
                })
            
            # Update the event
            updated_event = self.service.events().update(
                calendarId=calendar_id,
                eventId=event_id,
                body=event,
                sendUpdates='all'  # Send email notifications
            ).execute()
            
            logger.info(f"Successfully accepted invitation for event: {updated_event.get('summary')}")
            return True
        
        except HttpError as error:
            if error.resp.status == 404:
                logger.warning(f"Event {event_id} not found in calendar")
            else:
                logger.error(f"Error accepting invitation: {error}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error accepting invitation: {e}")
            return False
    
    def _get_user_email(self):
        """Get the authenticated user's email address."""
        try:
            # Get calendar list to find primary calendar owner
            calendar_list = self.service.calendarList().list().execute()
            
            for calendar in calendar_list.get('items', []):
                if calendar.get('primary', False):
                    return calendar.get('id')
            
            # Fallback: get from settings
            settings = self.service.settings().get(setting='timezone').execute()
            return settings.get('id', 'me')
        
        except HttpError as error:
            logger.error(f"Error getting user email: {error}")
            return 'me'
    
    def list_pending_invitations(self, max_results=10):
        """
        List pending calendar invitations.
        
        Args:
            max_results: Maximum number of events to return
        
        Returns:
            list: List of pending invitation events
        """
        try:
            # Get events where user hasn't responded
            events_result = self.service.events().list(
                calendarId='primary',
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            user_email = self._get_user_email()
            
            pending = []
            for event in events:
                attendees = event.get('attendees', [])
                for attendee in attendees:
                    if (attendee.get('email', '').lower() == user_email.lower() and
                        attendee.get('responseStatus') == 'needsAction'):
                        pending.append(event)
                        break
            
            logger.info(f"Found {len(pending)} pending invitations")
            return pending
        
        except HttpError as error:
            logger.error(f"Error listing pending invitations: {error}")
            return []
