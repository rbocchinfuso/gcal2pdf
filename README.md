# Google Calendar Event Search to PDF

A Python script that searches Google Calendar events based on a query and generates a professional PDF report.

## Features

- 🔍 Search calendar events by keyword/query across all event fields
- 📅 Configurable date range (search before and after today)
- 📄 Generate clean, formatted PDF reports with event details
- 🏷️ Includes event summary, date/time, location, and descriptions
- 🔐 OAuth 2.0 authentication with token caching

## Prerequisites

### Python Requirements

- Python 3.7+
- Required packages (install via pip):

```bash
pip install google-auth google-auth-oauthlib google-api-python-client reportlab
```

### Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis)
2. Create a new project or select an existing one
3. Enable the **Google Calendar API**
4. Create **OAuth 2.0 credentials**:
   - Click "Create Credentials" → "OAuth client ID"
   - Application type: **Desktop app**
   - Download the JSON file
5. Save the downloaded JSON as `credentials.json` in the same directory as this script

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install google-auth google-auth-oauthlib google-api-python-client reportlab
```

3. Set up your Google Cloud credentials as described above

## Usage

### Basic Usage

```bash
python calendar_to_pdf.py "search query"
```

### Command Line Options

```bash
python calendar_to_pdf.py "meeting" --output report.pdf --days 60
```

| Argument | Description | Default |
|----------|-------------|---------|
| `query` | Search query for calendar events (required) | - |
| `--output`, `-o` | Output PDF filename | `calendar_events.pdf` |
| `--days`, `-d` | Number of days to search before and after today | `30` |

### Examples

```bash
# Search for all events containing "team"
python calendar_to_pdf.py "team"

# Search for "conference" and save to custom filename
python calendar_to_pdf.py "conference" -o conference_events.pdf

# Search 90 days back and forward from today
python calendar_to_pdf.py "workshop" --days 90
```

## Authentication

On first run, the script will:
1. Open a browser window for Google authentication
2. Request permission to access your calendar (read-only)
3. Save a `token.json` file for future use

Subsequent runs will use the cached token until it expires.

> **Note:** The script uses read-only access (`calendar.readonly` scope) and cannot modify your calendar.

## Output

The generated PDF includes:
- Title with search query
- Generation timestamp
- Table of matching events with:
  - Event summary (truncated if long)
  - Date and time
  - Location
  - Description preview (if available)
- Total event count summary

## Troubleshooting

### Error: `credentials.json not found`
Ensure you've downloaded and saved your OAuth 2.0 credentials as `credentials.json` in the script directory.

### Error: `An error occurred: ...`
- Verify the Google Calendar API is enabled in your Google Cloud project
- Check that your OAuth credentials are configured correctly
- Try deleting `token.json` and re-authenticating

### No events found
- Check your search query spelling
- Increase the `--days` parameter to search a wider date range
- Verify the calendar has events matching your query

## Security Notes

- Keep your `credentials.json` file secure and never commit it to version control
- The `token.json` file contains your access credentials—treat it like a password
- This script only requests read-only access to your calendar

## License

This project is provided as-is for personal use.

## Contributing

Feel free to submit issues or pull requests for improvements!
