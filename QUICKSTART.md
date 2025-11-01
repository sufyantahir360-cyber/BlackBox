# Quick Start Guide

Get up and running with the Cirro Invitation Auto-Accept Agent in 5 minutes!

## Prerequisites Checklist

- [ ] Python 3.7+ installed
- [ ] Google account with Gmail
- [ ] 10 minutes for initial setup

## Step-by-Step Setup

### 1. Install Dependencies (2 minutes)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows

# Install packages
pip install -r requirements.txt
```

### 2. Get Google Credentials (5 minutes)

1. Visit [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Enable APIs:
   - Click "Enable APIs and Services"
   - Search for "Gmail API" → Enable
   - Search for "Google Calendar API" → Enable
4. Create credentials:
   - Go to "Credentials" tab
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app"
   - Download JSON file
5. Save as `credentials.json` in project folder

### 3. Configure (1 minute)

```bash
# Copy example config
cp .env.example .env

# Edit if needed (optional)
nano .env  # or use your favorite editor
```

Default config works for most cases!

### 4. First Run (2 minutes)

```bash
python agent.py
```

- Browser will open automatically
- Sign in with your Google account
- Click "Allow" to grant permissions
- Done! Agent is now authenticated

## Usage

### Check for invitations now:
```bash
python agent.py
```

### Run continuously (checks every 5 minutes):
```bash
python agent.py --mode continuous
```

### See what's pending:
```bash
python agent.py --list-pending
```

## What Happens Next?

1. Agent checks your Gmail for unread emails from Cirro
2. Finds calendar invitations in those emails
3. Automatically accepts them
4. Marks emails as read
5. Logs everything

## Testing

Send yourself a test invitation from a Cirro email address, then run:

```bash
python agent.py
```

Check your Google Calendar - the invitation should be accepted!

## Troubleshooting

**"credentials.json not found"**
→ Download OAuth credentials from Google Cloud Console

**"No invitations found"**
→ Make sure emails are unread and from Cirro domain

**Need more help?**
→ See full README.md for detailed troubleshooting

## Automation Options

### Linux/Mac - Cron Job
```bash
# Run every 5 minutes
crontab -e
# Add: */5 * * * * cd /path/to/project && /path/to/venv/bin/python agent.py
```

### Windows - Task Scheduler
Create a task that runs `agent.py` every 5 minutes

### Always Running
```bash
python agent.py --mode continuous
```

---

**That's it!** Your agent is ready to automatically accept Cirro invitations. 🎉
