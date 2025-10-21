# Zoom to Google Drive Automatic Sync

Python script that automatically downloads Zoom cloud recordings and uploads them to Google Drive with support for large files (3GB+).

## Features

- ✅ **No file size limits** - Handles 3GB, 6GB, even 10GB+ files
- ✅ **Resumable uploads** - Reliable uploads even with network interruptions
- ✅ **Automatic organization** - Creates folders by date and meeting name
- ✅ **Duplicate detection** - Tracks downloaded files to avoid re-downloading
- ✅ **Detailed logging** - Complete logs of all operations
- ✅ **Scheduled execution** - Run hourly, daily, or any schedule
- ✅ **Progress tracking** - Real-time download/upload progress
- ✅ **Error handling** - Graceful handling of failures with retries

## Quick Start

### 1. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 2. Configure

```bash
cp config.yaml.template config.yaml
# Edit config.yaml with your credentials
```

### 3. Run

```bash
python3 zoom_to_drive.py
```

## What You Need

- **Zoom Credentials** (from Zoom Marketplace Server-to-Server OAuth app):
  - Account ID
  - Client ID
  - Client Secret

- **Google Credentials**:
  - Service account JSON file
  - Google Drive folder ID
  - Folder shared with service account

See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for detailed setup steps.

## Configuration

Edit `config.yaml`:

```yaml
zoom:
  account_id: "YOUR_ZOOM_ACCOUNT_ID"
  client_id: "YOUR_ZOOM_CLIENT_ID"
  client_secret: "YOUR_ZOOM_CLIENT_SECRET"

google:
  credentials_file: "google_credentials.json"
  folder_id: "YOUR_GOOGLE_DRIVE_FOLDER_ID"

settings:
  lookback_days: 7  # How many days back to check
```

## File Organization

Recordings are saved in Google Drive with this structure:

```
Zoom Recordings/
├── 2025-10-20 - Team Standup/
│   ├── shared_screen_with_speaker_view_2025-10-20T09-00-00Z.mp4
│   ├── audio_only_2025-10-20T09-00-00Z.m4a
│   └── chat_file_2025-10-20T09-00-00Z.txt
├── 2025-10-20 - Client Meeting/
│   ├── shared_screen_with_speaker_view_2025-10-20T14-30-00Z.mp4  (3.2 GB)
│   └── audio_transcript_2025-10-20T14-30-00Z.vtt
```

## Usage

### Manual Execution

```bash
python3 zoom_to_drive.py
```

### Scheduled Execution

**Linux/Mac (Cron):**

```bash
# Edit crontab
crontab -e

# Run every hour at minute 0
0 * * * * cd /path/to/script && python3 zoom_to_drive.py >> zoom_sync.log 2>&1

# Run daily at 2 AM
0 2 * * * cd /path/to/script && python3 zoom_to_drive.py >> zoom_sync.log 2>&1
```

**Windows (Task Scheduler):**

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (Daily/Weekly)
4. Action: Start program → `python.exe`
5. Arguments: `zoom_to_drive.py`
6. Start in: `C:\path\to\script\directory`

## Monitoring

### View Logs

```bash
# Last 50 lines
tail -n 50 zoom_to_drive.log

# Follow in real-time
tail -f zoom_to_drive.log

# Search for errors
grep ERROR zoom_to_drive.log
```

### Check Download History

```bash
cat downloaded_files.json | python3 -m json.tool
```

### Clear Temp Files

```bash
rm -rf temp_downloads/*
```

## Output Example

```
================================================================================
Starting Zoom to Google Drive sync
================================================================================
Successfully authenticated with Zoom API
Successfully authenticated with Google Drive API
Fetching recordings from 2025-10-14 to 2025-10-21
Found 3 recording(s)

[1/3] Processing: Team Weekly Meeting (2025-10-20)
  Downloading to shared_screen_2025-10-20T09-00-00Z.mp4 (1.2 GB)
  Downloaded: 50 MB / 1.2 GB
  Downloaded: 100 MB / 1.2 GB
  ...
  Download complete: 1.2 GB
  Uploading to Google Drive: shared_screen_2025-10-20T09-00-00Z.mp4
  Upload progress: 10%
  Upload progress: 20%
  ...
  Upload complete: shared_screen_2025-10-20T09-00-00Z.mp4
  ✓ Successfully processed: shared_screen_2025-10-20T09-00-00Z.mp4

[2/3] Processing: Client Presentation (2025-10-20)
  Already downloaded: shared_screen_2025-10-20T14-30-00Z.mp4

[3/3] Processing: All Hands Meeting (2025-10-21)
  Downloading to shared_screen_2025-10-21T15-00-00Z.mp4 (3.8 GB)
  Downloaded: 50 MB / 3.8 GB
  ...

================================================================================
SUMMARY
================================================================================
Successfully processed: 2 file(s)
Skipped (already downloaded): 1 file(s)
Failed: 0 file(s)

Overall statistics:
Total files downloaded: 15
Total data downloaded: 24.5 GB
================================================================================
```

## Files Created

- `zoom_to_drive.log` - Detailed execution logs
- `downloaded_files.json` - Tracks which files have been downloaded
- `temp_downloads/` - Temporary storage during download (auto-cleaned)

## Troubleshooting

### No recordings found

- Check that you have cloud recordings from the last 7 days
- Verify recordings are "completed" in Zoom web portal
- Increase `lookback_days` in config.yaml

### Authentication failed

**Zoom:**
- Verify credentials in config.yaml
- Check that Zoom app is activated
- Ensure scopes are added (recording:read:admin, recording:write:admin)

**Google:**
- Verify service account JSON file exists
- Check that Drive folder is shared with service account email
- Ensure service account has "Editor" permission

### Upload fails

- Check internet connection
- Verify Drive folder ID is correct
- Ensure sufficient Google Drive storage space
- Check service account permissions

### Script crashes

- Check logs: `tail -n 100 zoom_to_drive.log`
- Verify all dependencies installed: `pip3 install -r requirements.txt`
- Check disk space: `df -h`

## Advanced

### Custom Folder Naming

Edit the `folder_name` line in `zoom_to_drive.py`:

```python
# Current: "2025-10-20 - Meeting Name"
folder_name = f"{meeting_date} - {sanitize_filename(meeting_topic)}"

# Change to: "Meeting Name [2025-10-20]"
folder_name = f"{sanitize_filename(meeting_topic)} [{meeting_date}]"
```

### Filter Specific File Types

Add filtering in the `process_recordings` function:

```python
# Skip audio-only files
if file_info.get('recording_type') == 'audio_only':
    logger.info(f"  Skipping audio file: {file_info.get('recording_type')}")
    continue
```

### Adjust Lookback Period

In `config.yaml`:

```yaml
settings:
  lookback_days: 14  # Check last 14 days
```

## Performance

- **Small files (<100MB):** ~1-2 minutes per file
- **Medium files (100MB-1GB):** ~5-10 minutes per file
- **Large files (1-3GB):** ~15-30 minutes per file
- **Very large files (3-6GB):** ~30-60 minutes per file

*Times vary based on internet speed*

## Comparison to Google Apps Script

| Feature | Python Script | Apps Script |
|---------|--------------|-------------|
| File size limit | ✅ None | ❌ 800MB |
| Reliability | ✅ High | ⚠️ Medium |
| Speed | ✅ Fast | ⚠️ Slower |
| Setup complexity | ⚠️ Medium | ✅ Easy |
| Hosting | ❌ Need server/computer | ✅ Cloud-based |
| Cost | ✅ Free (if you have server) | ✅ Free |
| Customization | ✅ Full control | ⚠️ Limited |
| Large files (3-6GB) | ✅ Automatic | ❌ Manual download |

## Requirements

- Python 3.8+
- Internet connection
- Zoom Workplace Pro (or higher) with cloud recording
- Google account with sufficient Drive storage

## Security

- Never commit `config.yaml` or `google_credentials.json` to version control
- Keep credentials secure and private
- Rotate credentials every 6-12 months
- Limit service account access to specific folder only

## License

Free to use and modify for personal and commercial purposes.

## Support

For detailed setup instructions, see [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)

For issues:
1. Check logs: `zoom_to_drive.log`
2. Verify configuration: `config.yaml`
3. Test manually before scheduling
4. Check Zoom and Google API status pages

## Author

Generated for automatic Zoom recording backup to Google Drive.

---

**Ready to get started?** See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for complete setup guide.
