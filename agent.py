#!/usr/bin/env python3
"""
Gmail Auto-Accept Agent for Cirro Invitations

This agent monitors Gmail for calendar invitations from Cirro
and automatically accepts them.
"""

import logging
import time
import sys
from datetime import datetime

from auth import GoogleAuthenticator
from gmail_monitor import GmailMonitor
from calendar_handler import CalendarHandler
import config

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CirroInvitationAgent:
    """Main agent that orchestrates invitation monitoring and acceptance."""
    
    def __init__(self):
        logger.info("Initializing Cirro Invitation Agent")
        
        # Authenticate and get services
        self.authenticator = GoogleAuthenticator()
        self.gmail_service = self.authenticator.get_gmail_service()
        self.calendar_service = self.authenticator.get_calendar_service()
        
        # Initialize monitors and handlers
        self.gmail_monitor = GmailMonitor(self.gmail_service)
        self.calendar_handler = CalendarHandler(self.calendar_service)
        
        logger.info("Agent initialized successfully")
    
    def process_invitations(self):
        """Process all pending Cirro invitations."""
        logger.info("Checking for new Cirro invitations...")
        
        try:
            # Get unread invitations from Cirro
            invitations = self.gmail_monitor.get_unread_invitations()
            
            if not invitations:
                logger.info("No new Cirro invitations found")
                return 0
            
            logger.info(f"Found {len(invitations)} invitation(s) from Cirro")
            
            accepted_count = 0
            
            for invitation in invitations:
                event_id = invitation.get('event_id')
                calendar_id = invitation.get('calendar_id', 'primary')
                subject = invitation.get('subject', 'Unknown')
                sender = invitation.get('sender', 'Unknown')
                message_id = invitation.get('message_id')
                
                logger.info(f"Processing invitation: {subject} from {sender}")
                
                # Accept the invitation
                success = self.calendar_handler.accept_invitation(
                    event_id=event_id,
                    calendar_id=calendar_id
                )
                
                if success:
                    accepted_count += 1
                    logger.info(f"✓ Accepted invitation: {subject}")
                    
                    # Mark email as read
                    if message_id:
                        self.gmail_monitor.mark_as_read(message_id)
                else:
                    logger.warning(f"✗ Failed to accept invitation: {subject}")
            
            logger.info(f"Successfully accepted {accepted_count}/{len(invitations)} invitation(s)")
            return accepted_count
        
        except Exception as e:
            logger.error(f"Error processing invitations: {e}", exc_info=True)
            return 0
    
    def run_once(self):
        """Run the agent once to process current invitations."""
        logger.info("=" * 60)
        logger.info("Running Cirro Invitation Agent (single run)")
        logger.info("=" * 60)
        
        accepted = self.process_invitations()
        
        logger.info("=" * 60)
        logger.info(f"Run completed. Accepted {accepted} invitation(s)")
        logger.info("=" * 60)
        
        return accepted
    
    def run_continuous(self):
        """Run the agent continuously, checking at regular intervals."""
        logger.info("=" * 60)
        logger.info("Starting Cirro Invitation Agent (continuous mode)")
        logger.info(f"Check interval: {config.CHECK_INTERVAL} seconds")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 60)
        
        try:
            while True:
                self.process_invitations()
                
                logger.info(f"Waiting {config.CHECK_INTERVAL} seconds until next check...")
                time.sleep(config.CHECK_INTERVAL)
        
        except KeyboardInterrupt:
            logger.info("\nAgent stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
            sys.exit(1)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Gmail Auto-Accept Agent for Cirro Invitations'
    )
    parser.add_argument(
        '--mode',
        choices=['once', 'continuous'],
        default='once',
        help='Run mode: once (default) or continuous'
    )
    parser.add_argument(
        '--list-pending',
        action='store_true',
        help='List pending invitations without accepting'
    )
    
    args = parser.parse_args()
    
    try:
        agent = CirroInvitationAgent()
        
        if args.list_pending:
            logger.info("Listing pending invitations...")
            pending = agent.calendar_handler.list_pending_invitations()
            
            if pending:
                print(f"\nFound {len(pending)} pending invitation(s):\n")
                for event in pending:
                    print(f"  • {event.get('summary', 'No title')}")
                    print(f"    Start: {event.get('start', {}).get('dateTime', 'N/A')}")
                    print(f"    Organizer: {event.get('organizer', {}).get('email', 'N/A')}")
                    print()
            else:
                print("\nNo pending invitations found.\n")
        
        elif args.mode == 'once':
            agent.run_once()
        else:
            agent.run_continuous()
    
    except FileNotFoundError as e:
        logger.error(f"\n{e}")
        logger.error("\nPlease follow the setup instructions in README.md")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Failed to start agent: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
