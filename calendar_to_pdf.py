#!/usr/bin/env python3
"""
Google Calendar Event Search to PDF

This script searches Google Calendar events based on a query and generates a PDF report.

Prerequisites:
1. Enable the Google Calendar API at https://console.cloud.google.com/apis
2. Create OAuth 2.0 credentials (Desktop app)
3. Download the credentials JSON file as 'credentials.json' in the same directory
4. First run will open a browser for authentication

Usage:
    python calendar_to_pdf.py "search query" [--output output.pdf] [--days 30]
"""

import argparse
import datetime
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


# If modifying scopes, delete the token.json file.
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def authenticate():
    """Authenticate with Google Calendar API and return the service object."""
    creds = None
    token_path = Path("token.json")
    creds_path = Path("credentials.json")

    if not creds_path.exists():
        print(f"Error: {creds_path} not found.")
        print("Please download your OAuth 2.0 credentials from Google Cloud Console")
        print("and save them as 'credentials.json' in this directory.")
        print("\nSteps:")
        print("1. Go to https://console.cloud.google.com/apis")
        print("2. Enable Google Calendar API")
        print("3. Create OAuth 2.0 credentials (Desktop app)")
        print("4. Download the JSON file and rename to 'credentials.json'")
        sys.exit(1)

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    try:
        service = build("calendar", "v3", credentials=creds)
        return service
    except Exception as e:
        print(f"Error building service: {e}")
        sys.exit(1)


def search_events(service, query, days=30):
    """Search for calendar events matching the query within the specified days."""
    now = datetime.datetime.utcnow()
    start_date = now - datetime.timedelta(days=days)
    end_date = now + datetime.timedelta(days=days)

    events_found = []

    try:
        # Use freeTextQuery to search across all fields
        request = service.events().list(
            calendarId="primary",
            timeMin=start_date.isoformat() + "Z",
            timeMax=end_date.isoformat() + "Z",
            q=query,
            singleEvents=True,
            orderBy="startTime",
            maxResults=250
        )

        while request is not None:
            results = request.execute()
            events = results.get("items", [])
            
            for event in events:
                events_found.append({
                    "summary": event.get("summary", "No Title"),
                    "start": event.get("start", {}).get("dateTime", event.get("start", {}).get("date", "Unknown")),
                    "end": event.get("end", {}).get("dateTime", event.get("end", {}).get("date", "Unknown")),
                    "location": event.get("location", ""),
                    "description": event.get("description", "")
                })
            
            request = service.events().list_next(request, results)

    except HttpError as error:
        print(f"An error occurred: {error}")
        sys.exit(1)

    return events_found


def create_pdf(events, query, output_path):
    """Create a PDF document from the list of events."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )

    elements = []
    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center
    )
    elements.append(Paragraph(f"Calendar Events: {query}", title_style))
    
    # Subtitle with date range info
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=12,
        textColor=colors.gray,
        spaceAfter=20,
        alignment=1
    )
    elements.append(Paragraph(f"Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", subtitle_style))
    elements.append(Spacer(1, 0.25 * inch))

    if not events:
        no_results_style = ParagraphStyle(
            "NoResults",
            parent=styles["Normal"],
            fontSize=14,
            textColor=colors.darkblue,
            alignment=1
        )
        elements.append(Paragraph("No events found matching your search query.", no_results_style))
    else:
        # Table header
        data = [["Event", "Date & Time", "Location"]]
        
        # Add events to table
        for event in events:
            # Parse and format the start time
            start_str = event["start"]
            try:
                if "T" in start_str:
                    dt = datetime.datetime.fromisoformat(start_str.replace("Z", "+00:00"))
                    formatted_date = dt.strftime("%Y-%m-%d %H:%M")
                else:
                    formatted_date = start_str
            except:
                formatted_date = start_str
            
            summary = event["summary"][:50] + "..." if len(event["summary"]) > 50 else event["summary"]
            location = event["location"][:30] + "..." if len(event["location"]) > 30 else event["location"]
            
            data.append([summary, formatted_date, location])
            
            # Add description as a separate row if it exists
            if event["description"]:
                desc = event["description"][:100] + "..." if len(event["description"]) > 100 else event["description"]
                data.append([f"  → {desc}", "", ""])

        # Create table
        table = Table(data, colWidths=[3 * inch, 2 * inch, 2 * inch])
        
        # Table style
        table.setStyle(TableStyle([
            # Header
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 12),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
            
            # Data rows
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.5 * inch))
        
        # Summary
        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.darkblue,
            alignment=0
        )
        elements.append(Paragraph(f"<b>Total events found:</b> {len(events)}", summary_style))

    # Build PDF
    doc.build(elements)
    print(f"PDF created successfully: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Search Google Calendar events and create a PDF report."
    )
    parser.add_argument(
        "query",
        help="Search query for calendar events"
    )
    parser.add_argument(
        "--output", "-o",
        default="calendar_events.pdf",
        help="Output PDF filename (default: calendar_events.pdf)"
    )
    parser.add_argument(
        "--days", "-d",
        type=int,
        default=30,
        help="Number of days to search before and after today (default: 30)"
    )

    args = parser.parse_args()

    print(f"Authenticating with Google Calendar...")
    service = authenticate()
    
    print(f'Searching for events matching: "{args.query}"')
    print(f"Search range: ±{args.days} days from today")
    
    events = search_events(service, args.query, args.days)
    
    print(f"Found {len(events)} event(s)")
    
    create_pdf(events, args.query, args.output)


if __name__ == "__main__":
    main()
