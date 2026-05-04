"""
drive_export.py — Saves an HTML report file to Google Drive.

Setup (one-time):
  1. Go to https://console.cloud.google.com/
  2. Create a project → Enable the Google Drive API
  3. Create a Service Account → Download the JSON key
  4. Set environment variable: GOOGLE_SERVICE_ACCOUNT_JSON=/path/to/key.json
     (or paste the JSON content into GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT)
  5. Share your target Google Drive folder with the service account email
  6. Set environment variable: GOOGLE_DRIVE_FOLDER_ID=<folder_id_from_drive_url>
"""

import os
import io
import json
import logging

logger = logging.getLogger(__name__)

FOLDER_ID = os.environ.get("GOOGLE_DRIVE_FOLDER_ID", "")
SA_JSON_PATH    = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "")
SA_JSON_CONTENT = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT", "")


def _get_drive_service():
    """Build and return an authenticated Google Drive service."""
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        if SA_JSON_CONTENT:
            info = json.loads(SA_JSON_CONTENT)
        elif SA_JSON_PATH and os.path.exists(SA_JSON_PATH):
            with open(SA_JSON_PATH) as f:
                info = json.load(f)
        else:
            raise RuntimeError(
                "No Google service account credentials found. "
                "Set GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT."
            )

        creds = service_account.Credentials.from_service_account_info(
            info, scopes=["https://www.googleapis.com/auth/drive.file"]
        )
        return build("drive", "v3", credentials=creds)
    except ImportError:
        raise RuntimeError(
            "google-auth and google-api-python-client are not installed. "
            "Run: pip install google-auth google-api-python-client"
        )


def save_to_drive(html_content: str, filename: str) -> str:
    """
    Upload an HTML string as a file to Google Drive.
    Returns the file ID on success, or raises an exception.

    filename format: ClientName_YYYY-MM-DD.html
    """
    if not FOLDER_ID:
        logger.warning("GOOGLE_DRIVE_FOLDER_ID not set — skipping Drive upload.")
        return ""

    service = _get_drive_service()

    file_metadata = {
        "name": filename,
        "mimeType": "text/html",
        "parents": [FOLDER_ID],
    }

    media = _MediaUpload(html_content.encode("utf-8"), mimetype="text/html")

    uploaded = service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id, webViewLink",
    ).execute()

    file_id = uploaded.get("id", "")
    link    = uploaded.get("webViewLink", "")
    logger.info(f"Uploaded to Drive: {filename} → {link}")
    return file_id


class _MediaUpload:
    """Minimal in-memory media upload helper (avoids writing temp files)."""
    def __init__(self, data: bytes, mimetype: str):
        self._data = data
        self._mimetype = mimetype

    def chunksize(self):
        return len(self._data)

    def mimetype(self):
        return self._mimetype

    def size(self):
        return len(self._data)

    def resumable(self):
        return False

    def getbytes(self, start, length):
        return self._data[start: start + length]

    # googleapiclient expects this interface
    def _to_json(self):
        return {}


def save_to_drive_simple(html_content: str, filename: str) -> bool:
    """
    Fallback: save to local ./reports/ folder if Drive is not configured.
    Always succeeds.
    """
    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html_content)
    logger.info(f"Saved locally: {path}")
    return True
