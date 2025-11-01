"""Authentication module for Google APIs using OAuth 2.0."""

import os.path
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class GoogleAuthenticator:
    """Handles OAuth 2.0 authentication for Gmail and Calendar APIs."""
    
    def __init__(self):
        self.creds = None
        self._load_or_create_credentials()
    
    def _load_or_create_credentials(self):
        """Load existing credentials or create new ones via OAuth flow."""
        if os.path.exists(config.TOKEN_FILE):
            logger.info("Loading existing credentials from token.json")
            self.creds = Credentials.from_authorized_user_file(
                config.TOKEN_FILE, 
                config.SCOPES
            )
        
        # Refresh or create new credentials if needed
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                logger.info("Refreshing expired credentials")
                self.creds.refresh(Request())
            else:
                if not os.path.exists(config.CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"{config.CREDENTIALS_FILE} not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                logger.info("Starting OAuth 2.0 flow")
                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CREDENTIALS_FILE, 
                    config.SCOPES
                )
                self.creds = flow.run_local_server(port=0)
            
            # Save credentials for future use
            with open(config.TOKEN_FILE, 'w') as token:
                token.write(self.creds.to_json())
                logger.info("Credentials saved to token.json")
    
    def get_gmail_service(self):
        """Build and return Gmail API service."""
        try:
            service = build('gmail', 'v1', credentials=self.creds)
            logger.info("Gmail service initialized")
            return service
        except HttpError as error:
            logger.error(f"Failed to build Gmail service: {error}")
            raise
    
    def get_calendar_service(self):
        """Build and return Calendar API service."""
        try:
            service = build('calendar', 'v3', credentials=self.creds)
            logger.info("Calendar service initialized")
            return service
        except HttpError as error:
            logger.error(f"Failed to build Calendar service: {error}")
            raise
