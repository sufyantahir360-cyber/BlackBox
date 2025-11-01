"""Configuration management for Gmail Auto-Accept Agent."""

import os
from dotenv import load_dotenv

load_dotenv()

# Google API Scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/calendar.events'
]

# Cirro sender patterns
CIRRO_SENDER_PATTERNS = os.getenv(
    'CIRRO_SENDER_PATTERNS', 
    '@cirro.com,@cirro.io'
).split(',')

# Check interval in seconds
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '300'))

# Maximum emails to check per run
MAX_EMAILS_TO_CHECK = int(os.getenv('MAX_EMAILS_TO_CHECK', '50'))

# Log level
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# File paths
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'
