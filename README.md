# Gmail Auto-Accept Agent for Cirro Invitations

An automated Python agent that monitors your Gmail inbox for calendar invitations from Cirro and automatically accepts them.

## Features

- 🔐 Secure OAuth 2.0 authentication with Google APIs
- 📧 Monitors Gmail for unread emails from Cirro
- 📅 Automatically accepts calendar invitations
- ✅ Marks processed emails as read
- 🔄 Supports both one-time and continuous monitoring modes
- 📊 Comprehensive logging
- ⚙️ Configurable via environment variables

## Prerequisites

- Python 3.7 or higher
- A Google account with Gmail and Google Calendar
- Google Cloud Project with Gmail and Calendar APIs enabled

## Setup Instructions

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - Gmail API
   - Google Calendar API

### 2. Create OAuth 2.0 Credentials

1. In Google Cloud Console, go to **APIs & Services > Credentials**
2. Click **Create Credentials > OAuth client ID**
3. Choose **Desktop app** as the application type
4. Download the credentials JSON file
5. Rename it to `credentials.json` and place it in the project root directory

### 3. Install Dependencies

```bash
# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 4. Configure the Agent

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` to customize settings:
   ```bash
   # Cirro sender email patterns (comma-separated)
   CIRRO_SENDER_PATTERNS=@cirro.com,@cirro.io,noreply@cirro.com
   
   # Check interval for continuous mode (seconds)
   CHECK_INTERVAL=300
   
   # Maximum emails to check per run
   MAX_EMAILS_TO_CHECK=50
   
   # Log level (DEBUG, INFO, WARNING, ERROR)
   LOG_LEVEL=INFO
   ```

### 5. First Run - Authentication

On the first run, the agent will open a browser window for OAuth authentication:

```bash
python agent.py
```

1. Sign in with your Google account
2. Grant the requested permissions:
   - Read Gmail messages
   - Manage calendar events
3. The agent will save your credentials in `token.json` for future use

## Usage

### Run Once (Default)

Process current invitations and exit:

```bash
python agent.py
```

or explicitly:

```bash
python agent.py --mode once
```

### Continuous Mode

Run continuously, checking for new invitations at regular intervals:

```bash
python agent.py --mode continuous
```

Press `Ctrl+C` to stop the agent.

### List Pending Invitations

View pending invitations without accepting them:

```bash
python agent.py --list-pending
```

## How It Works

1. **Authentication**: Uses OAuth 2.0 to securely access Gmail and Calendar APIs
2. **Email Monitoring**: Searches for unread emails from Cirro senders
3. **Invitation Detection**: Identifies calendar invitations in email content
4. **Auto-Accept**: Updates the calendar event to accept the invitation
5. **Mark as Read**: Marks processed emails as read to avoid reprocessing

## Project Structure

```
.
├── agent.py              # Main agent orchestrator
├── auth.py               # OAuth 2.0 authentication handler
├── gmail_monitor.py      # Gmail monitoring service
├── calendar_handler.py   # Calendar invitation handler
├── config.py             # Configuration management
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment configuration
├── .gitignore           # Git ignore rules
├── credentials.json     # Google OAuth credentials (you provide)
└── token.json           # Saved authentication token (auto-generated)
```

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CIRRO_SENDER_PATTERNS` | Comma-separated email patterns to match Cirro senders | `@cirro.com,@cirro.io` |
| `CHECK_INTERVAL` | Seconds between checks in continuous mode | `300` (5 minutes) |
| `MAX_EMAILS_TO_CHECK` | Maximum emails to process per run | `50` |
| `LOG_LEVEL` | Logging verbosity (DEBUG, INFO, WARNING, ERROR) | `INFO` |

### Customizing Cirro Patterns

Update `CIRRO_SENDER_PATTERNS` in `.env` to match your Cirro email addresses:

```bash
# Match specific addresses
CIRRO_SENDER_PATTERNS=invitations@cirro.com,noreply@cirro.com

# Match entire domain
CIRRO_SENDER_PATTERNS=@cirro.com

# Match multiple domains
CIRRO_SENDER_PATTERNS=@cirro.com,@cirro.io,@cirro.app
```

## Testing

### Manual Testing

1. **Test Authentication**:
   ```bash
   python agent.py --list-pending
   ```
   This verifies OAuth setup and API access.

2. **Test with Real Invitation**:
   - Have someone from Cirro send you a calendar invitation
   - Run the agent:
     ```bash
     python agent.py
     ```
   - Check your calendar to verify the invitation was accepted

3. **Test Continuous Mode**:
   ```bash
   python agent.py --mode continuous
   ```
   Monitor the logs for activity.

### Verification Steps

1. **Check Logs**: Review console output for any errors
2. **Verify Calendar**: Open Google Calendar and check accepted events
3. **Check Gmail**: Verify processed emails are marked as read
4. **Test Edge Cases**:
   - Invitations from non-Cirro senders (should be ignored)
   - Already accepted invitations (should handle gracefully)
   - Invalid or malformed invitations

## Troubleshooting

### "credentials.json not found"

Download OAuth credentials from Google Cloud Console and place in project root.

### "Invalid grant" or "Token expired"

Delete `token.json` and re-authenticate:
```bash
rm token.json
python agent.py
```

### No invitations detected

1. Verify `CIRRO_SENDER_PATTERNS` matches the sender's email
2. Check that emails are unread
3. Increase `LOG_LEVEL=DEBUG` for detailed logs
4. Verify the email contains a calendar invitation (ICS format)

### Permission errors

Ensure you granted all requested permissions during OAuth flow. Delete `token.json` and re-authenticate with proper permissions.

## Security Considerations

- **Credentials**: Never commit `credentials.json` or `token.json` to version control
- **Scopes**: The agent only requests necessary permissions (read Gmail, manage calendar events)
- **Token Storage**: Tokens are stored locally in `token.json`
- **HTTPS**: All API communication uses HTTPS

## Automation

### Run as Cron Job (Linux/Mac)

Edit crontab:
```bash
crontab -e
```

Add entry to run every 5 minutes:
```bash
*/5 * * * * cd /path/to/project && /path/to/venv/bin/python agent.py >> logs/agent.log 2>&1
```

### Run as Scheduled Task (Windows)

Use Task Scheduler to run `agent.py` at regular intervals.

### Run as Systemd Service (Linux)

Create `/etc/systemd/system/cirro-agent.service`:

```ini
[Unit]
Description=Cirro Invitation Auto-Accept Agent
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/project
ExecStart=/path/to/venv/bin/python agent.py --mode continuous
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable cirro-agent
sudo systemctl start cirro-agent
```

## Limitations

- Only processes unread emails
- Requires internet connection
- Depends on Google API availability
- Calendar invitation format must be standard ICS

## Contributing

Feel free to submit issues or pull requests for improvements.

## License

MIT License - feel free to use and modify as needed.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs with `LOG_LEVEL=DEBUG`
3. Verify Google API quotas and limits
4. Ensure credentials and permissions are correct

---

**Note**: This agent is designed for personal use. Ensure compliance with your organization's policies before deploying.
