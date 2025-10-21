#!/usr/bin/env python3
"""
Zoom Recording to Google Drive Sync Script

Automatically downloads Zoom cloud recordings and uploads them to Google Drive.
Supports files of any size (including 3-6GB+ files) with resumable uploads.

Author: Generated for Zoom to Drive automation
"""

import os
import sys
import json
import logging
import time
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import yaml

# Google Drive imports
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Configuration
SCRIPT_DIR = Path(__file__).parent
CONFIG_FILE = SCRIPT_DIR / "config.yaml"
TRACKING_FILE = SCRIPT_DIR / "downloaded_files.json"
LOG_FILE = SCRIPT_DIR / "zoom_to_drive.log"
TEMP_DIR = SCRIPT_DIR / "temp_downloads"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class Config:
    """Configuration manager"""

    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            logger.error(f"Configuration file not found: {self.config_path}")
            logger.error("Please create config.yaml from config.yaml.template")
            sys.exit(1)

        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def get(self, *keys, default=None):
        """Get nested configuration value"""
        value = self.config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return default
        return value if value is not None else default


class DownloadTracker:
    """Track which files have been downloaded"""

    def __init__(self, tracking_file: Path):
        self.tracking_file = tracking_file
        self.downloaded = self._load_tracking()

    def _load_tracking(self) -> dict:
        """Load tracking data from JSON file"""
        if self.tracking_file.exists():
            with open(self.tracking_file, 'r') as f:
                return json.load(f)
        return {}

    def _save_tracking(self):
        """Save tracking data to JSON file"""
        with open(self.tracking_file, 'w') as f:
            json.dump(self.downloaded, f, indent=2)

    def is_downloaded(self, file_id: str) -> bool:
        """Check if file has been downloaded"""
        return file_id in self.downloaded

    def mark_downloaded(self, file_id: str, meeting_topic: str, file_info: dict):
        """Mark file as downloaded"""
        self.downloaded[file_id] = {
            'downloaded_at': datetime.now().isoformat(),
            'meeting_topic': meeting_topic,
            'file_type': file_info.get('recording_type', 'unknown'),
            'file_size': file_info.get('file_size', 0)
        }
        self._save_tracking()

    def get_stats(self) -> dict:
        """Get download statistics"""
        total_files = len(self.downloaded)
        total_size = sum(f.get('file_size', 0) for f in self.downloaded.values())
        return {
            'total_files': total_files,
            'total_size': total_size,
            'total_size_gb': round(total_size / (1024**3), 2)
        }


class ZoomAPI:
    """Zoom API client"""

    def __init__(self, account_id: str, client_id: str, client_secret: str):
        self.account_id = account_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_expires_at = None

    def _get_access_token(self) -> str:
        """Get Zoom access token using Server-to-Server OAuth"""
        if self.access_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at:
                return self.access_token

        logger.info("Getting new Zoom access token...")

        url = "https://zoom.us/oauth/token"

        response = requests.post(
            url,
            auth=(self.client_id, self.client_secret),
            data={
                'grant_type': 'account_credentials',
                'account_id': self.account_id
            }
        )

        if response.status_code != 200:
            logger.error(f"Failed to get Zoom access token: {response.text}")
            raise Exception(f"Zoom authentication failed: {response.status_code}")

        data = response.json()
        self.access_token = data['access_token']
        # Token expires in 1 hour, refresh 5 minutes before
        self.token_expires_at = datetime.now() + timedelta(seconds=data['expires_in'] - 300)

        logger.info("Successfully authenticated with Zoom API")
        return self.access_token

    def get_recordings(self, days: int = 7) -> List[dict]:
        """Get recordings from the last N days"""
        token = self._get_access_token()

        from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        to_date = datetime.now().strftime('%Y-%m-%d')

        logger.info(f"Fetching recordings from {from_date} to {to_date}")

        all_recordings = []
        next_page_token = ''

        while True:
            url = f"https://api.zoom.us/v2/users/me/recordings"
            params = {
                'from': from_date,
                'to': to_date,
                'page_size': 300
            }

            if next_page_token:
                params['next_page_token'] = next_page_token

            response = requests.get(
                url,
                headers={'Authorization': f'Bearer {token}'},
                params=params
            )

            if response.status_code != 200:
                logger.error(f"Failed to fetch recordings: {response.text}")
                raise Exception(f"Failed to fetch recordings: {response.status_code}")

            data = response.json()

            if data.get('meetings'):
                all_recordings.extend(data['meetings'])

            next_page_token = data.get('next_page_token', '')
            if not next_page_token:
                break

        logger.info(f"Found {len(all_recordings)} recording(s)")
        return all_recordings

    def download_file(self, download_url: str, output_path: Path, file_size: int = 0) -> bool:
        """Download a file from Zoom with progress tracking"""
        token = self._get_access_token()

        # Add access token to URL
        if '?' in download_url:
            download_url += f'&access_token={token}'
        else:
            download_url += f'?access_token={token}'

        logger.info(f"Downloading to {output_path.name} ({format_size(file_size)})")

        try:
            response = requests.get(download_url, stream=True, timeout=300)

            if response.status_code != 200:
                logger.error(f"Download failed: HTTP {response.status_code}")
                return False

            # Create temp directory if it doesn't exist
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Download with progress
            downloaded = 0
            chunk_size = 8192  # 8KB chunks

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        # Log progress every 50MB
                        if downloaded % (50 * 1024 * 1024) < chunk_size:
                            logger.info(f"  Downloaded: {format_size(downloaded)} / {format_size(file_size)}")

            actual_size = output_path.stat().st_size
            logger.info(f"  Download complete: {format_size(actual_size)}")

            return True

        except Exception as e:
            logger.error(f"Download error: {str(e)}")
            if output_path.exists():
                output_path.unlink()
            return False


class GoogleDriveAPI:
    """Google Drive API client"""

    def __init__(self, credentials_file: Path, folder_id: str):
        self.credentials_file = credentials_file
        self.folder_id = folder_id
        self.service = self._get_service()

    def _get_service(self):
        """Initialize Google Drive service"""
        if not self.credentials_file.exists():
            logger.error(f"Google credentials file not found: {self.credentials_file}")
            logger.error("Please download credentials from Google Cloud Console")
            sys.exit(1)

        try:
            # Use service account credentials
            credentials = service_account.Credentials.from_service_account_file(
                str(self.credentials_file),
                scopes=['https://www.googleapis.com/auth/drive.file']
            )

            service = build('drive', 'v3', credentials=credentials)
            logger.info("Successfully authenticated with Google Drive API")
            return service

        except Exception as e:
            logger.error(f"Failed to initialize Google Drive API: {str(e)}")
            sys.exit(1)

    def get_or_create_folder(self, folder_name: str, parent_id: Optional[str] = None) -> str:
        """Get or create a folder in Google Drive"""
        parent = parent_id or self.folder_id

        # Search for existing folder
        query = f"name='{folder_name}' and '{parent}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"

        try:
            results = self.service.files().list(
                q=query,
                fields='files(id, name)',
                pageSize=1
            ).execute()

            files = results.get('files', [])

            if files:
                logger.debug(f"Folder exists: {folder_name}")
                return files[0]['id']

            # Create folder
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [parent]
            }

            folder = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()

            logger.info(f"Created folder: {folder_name}")
            return folder['id']

        except HttpError as e:
            logger.error(f"Error creating folder: {str(e)}")
            raise

    def upload_file(self, file_path: Path, folder_id: str, file_name: Optional[str] = None) -> Optional[str]:
        """Upload a file to Google Drive with resumable upload"""
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None

        upload_name = file_name or file_path.name
        file_size = file_path.stat().st_size

        logger.info(f"Uploading to Google Drive: {upload_name} ({format_size(file_size)})")

        try:
            # Determine MIME type
            mime_type = get_mime_type(file_path.suffix)

            file_metadata = {
                'name': upload_name,
                'parents': [folder_id]
            }

            # Use resumable upload for large files
            media = MediaFileUpload(
                str(file_path),
                mimetype=mime_type,
                resumable=True,
                chunksize=10 * 1024 * 1024  # 10MB chunks
            )

            request = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,size'
            )

            response = None
            last_progress = 0

            while response is None:
                status, response = request.next_chunk()

                if status:
                    progress = int(status.progress() * 100)
                    # Log every 10% progress
                    if progress >= last_progress + 10:
                        logger.info(f"  Upload progress: {progress}%")
                        last_progress = progress

            file_id = response.get('id')
            logger.info(f"  Upload complete: {upload_name} (ID: {file_id})")

            return file_id

        except HttpError as e:
            logger.error(f"Upload error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected upload error: {str(e)}")
            return None


def format_size(bytes_size: int) -> str:
    """Format bytes to human-readable size"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def sanitize_filename(name: str) -> str:
    """Sanitize filename to remove invalid characters"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name[:255]  # Limit length


def get_mime_type(extension: str) -> str:
    """Get MIME type from file extension"""
    mime_types = {
        '.mp4': 'video/mp4',
        '.m4a': 'audio/mp4',
        '.mp3': 'audio/mpeg',
        '.txt': 'text/plain',
        '.vtt': 'text/vtt',
        '.json': 'application/json',
        '.csv': 'text/csv'
    }
    return mime_types.get(extension.lower(), 'application/octet-stream')


def process_recordings(config: Config, tracker: DownloadTracker):
    """Main processing function"""

    logger.info("="*80)
    logger.info("Starting Zoom to Google Drive sync")
    logger.info("="*80)

    # Initialize APIs
    zoom = ZoomAPI(
        config.get('zoom', 'account_id'),
        config.get('zoom', 'client_id'),
        config.get('zoom', 'client_secret')
    )

    drive = GoogleDriveAPI(
        Path(config.get('google', 'credentials_file')),
        config.get('google', 'folder_id')
    )

    # Get recordings
    lookback_days = config.get('settings', 'lookback_days', default=7)
    recordings = zoom.get_recordings(days=lookback_days)

    if not recordings:
        logger.info("No recordings found")
        return

    # Process each recording
    stats = {'success': 0, 'skipped': 0, 'failed': 0}

    for i, meeting in enumerate(recordings, 1):
        meeting_topic = meeting.get('topic', 'Untitled Meeting')
        meeting_date = meeting.get('start_time', '')[:10]  # YYYY-MM-DD

        logger.info(f"\n[{i}/{len(recordings)}] Processing: {meeting_topic} ({meeting_date})")

        # Create folder for this meeting
        folder_name = f"{meeting_date} - {sanitize_filename(meeting_topic)}"
        try:
            meeting_folder_id = drive.get_or_create_folder(folder_name)
        except Exception as e:
            logger.error(f"Failed to create folder: {str(e)}")
            continue

        # Process each recording file
        recording_files = meeting.get('recording_files', [])

        for file_info in recording_files:
            # Skip if not completed
            if file_info.get('status') != 'completed':
                logger.info(f"  Skipping incomplete file: {file_info.get('recording_type')}")
                continue

            # Skip if no download URL
            if not file_info.get('download_url'):
                logger.info(f"  Skipping file without download URL: {file_info.get('recording_type')}")
                continue

            file_id = file_info.get('id')

            # Check if already downloaded
            if tracker.is_downloaded(file_id):
                logger.info(f"  Already downloaded: {file_info.get('recording_type')}")
                stats['skipped'] += 1
                continue

            # Prepare filename
            recording_type = file_info.get('recording_type', 'unknown')
            file_extension = file_info.get('file_extension') or file_info.get('file_type', 'mp4').lower()
            timestamp = file_info.get('recording_start', '').replace(':', '-').split('.')[0]
            filename = f"{recording_type}_{timestamp}.{file_extension}"

            # Download file
            temp_file = TEMP_DIR / filename

            if zoom.download_file(
                file_info['download_url'],
                temp_file,
                file_info.get('file_size', 0)
            ):
                # Upload to Google Drive
                if drive.upload_file(temp_file, meeting_folder_id, filename):
                    # Mark as downloaded
                    tracker.mark_downloaded(file_id, meeting_topic, file_info)
                    stats['success'] += 1

                    # Delete temp file
                    temp_file.unlink()
                    logger.info(f"  ✓ Successfully processed: {filename}")
                else:
                    stats['failed'] += 1
                    logger.error(f"  ✗ Upload failed: {filename}")
            else:
                stats['failed'] += 1
                logger.error(f"  ✗ Download failed: {filename}")

            # Small delay between files
            time.sleep(1)

    # Print summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    logger.info(f"Successfully processed: {stats['success']} file(s)")
    logger.info(f"Skipped (already downloaded): {stats['skipped']} file(s)")
    logger.info(f"Failed: {stats['failed']} file(s)")

    overall_stats = tracker.get_stats()
    logger.info(f"\nOverall statistics:")
    logger.info(f"Total files downloaded: {overall_stats['total_files']}")
    logger.info(f"Total data downloaded: {overall_stats['total_size_gb']} GB")
    logger.info("="*80)


def main():
    """Main entry point"""

    # Create temp directory
    TEMP_DIR.mkdir(exist_ok=True)

    try:
        # Load configuration
        config = Config(CONFIG_FILE)

        # Initialize tracker
        tracker = DownloadTracker(TRACKING_FILE)

        # Process recordings
        process_recordings(config, tracker)

        logger.info("\nSync completed successfully")

    except KeyboardInterrupt:
        logger.info("\nSync interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\nFatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
