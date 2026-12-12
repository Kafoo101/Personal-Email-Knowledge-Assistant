import base64
import html
import re
from pathlib import Path
from email.utils import getaddresses
from datetime import datetime, timezone

from bs4 import BeautifulSoup, Comment
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from psycopg.types.json import Jsonb

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CREDENTIALS_FILE = "gmail_credentials.json"
TOKEN_FILE = "token.json"

NON_CONTENT_TAGS = ["style", "script", "head", "title", "xml", "meta", "link"]
HIDDEN_STYLE = re.compile(r"display\s*:\s*none|mso-hide\s*:\s*all", re.IGNORECASE)
INVISIBLE_CHARS = re.compile(r"[\u034f\u200a\u200b\u200c\u200d\ufeff]")

# ======================== Email Body Cleaning ========================

def base64_decode(data):
    return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
 
 
def find_part(payload, mime_type):
    """Depth-first search for the first part of the given MIME type that has data."""
    data = payload.get("body", {}).get("data")
    if payload.get("mimeType") == mime_type and data:
        return base64_decode(data)
    for part in payload.get("parts") or []:
        found = find_part(part, mime_type)
        if found:
            return found
    return None
 
 
def extract_body(payload):
    data = payload.get("body", {}).get("data")
    if data:
        return base64_decode(data), payload.get("mimeType", "text/plain")
 
    for mime_type in ("text/plain", "text/html"):
        body = find_part(payload, mime_type)
        if body:
            return body, mime_type
    return None, None
 
 
def html_cleaner(text):
    soup = BeautifulSoup(text, "html.parser")
    for tag in soup(NON_CONTENT_TAGS):
        tag.decompose()
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()
    for hidden in soup.find_all(style=HIDDEN_STYLE):
        hidden.decompose()
    return soup.get_text(separator=" ")
 
 
def plaintext_cleaner(text):
    """Clean 'plain text' parts that still contain HTML/Outlook fragments."""
    text = html.unescape(text)
    text = re.sub(r"<!--\[if mso\]>.*?<!\[endif\]-->", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<!--\[if[^\]]*\]>(?:<!-->)?", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"(?:<!--)?<!\[endif\]-->", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<!--[^>]*-->", " ", text)
    return re.sub(r"<(?!https?://)[^>]+>", " ", text)
 
 
def clean_email_body(text, mime_type="text/plain"):
    if not text:
        return None
 
    text = html_cleaner(text) if mime_type == "text/html" else plaintext_cleaner(text)
 
    text = re.sub(r"[=\-_]{3,}", " ", text)
    text = INVISIBLE_CHARS.sub("", text)
    return re.sub(r"\s+", " ", text).strip()

# ======================== Gmail API ========================

def get_gmail_service():
    creds = None
    if Path(TOKEN_FILE).exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        #If credentials expire and refresh token exist, refresh them
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port = 0)
        Path(TOKEN_FILE).write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)

def get_user_account(service):
    return service.users().getProfile(userId="me").execute()["emailAddress"]

def get_gmail_messages_id(service, days):
    ids, page_token = [], None
    while True:
        result = service.users().messages().list(userId = "me", q = f"newer_than:{days}d", pageToken = page_token).execute()
        ids.extend(message['id'] for message in result.get('messages', []))
        page_token = result.get('nextPageToken')
        if not page_token:
            return ids

def get_gmail_message_details_formatted(service, account, gmail_id):
    email   = service.users().messages().get(userId = "me", id = gmail_id, format = "full").execute()
    payload = email['payload']

    # Thread id, labels, direction, archive status
    thread_id   = email['threadId']
    labels      = email.get('labelIds', [])
    direction   = "sent" if "SENT" in labels else "received"
    archived    = "archived" if {"INBOX", "SENT", "DRAFT"}.isdisjoint(labels) else "regular"

    # Sender, recipient, subject, time received
    headers             = {h['name'].lower() : h['value'] for h in payload.get('headers', [])}
    sender              = headers.get('from')
    original_subject    = headers.get('subject')
    recipients          = [address for _, address in getaddresses([headers.get('to', "")]) if address]
    received_at         = datetime.fromtimestamp(int(email['internalDate']) / 1000, tz = timezone.utc)

    # Body
    body                = clean_email_body(*extract_body(payload))
    
    return [account, gmail_id, thread_id, sender, Jsonb(recipients), original_subject, "later", "later", received_at, direction, labels, archived, "pending", body]