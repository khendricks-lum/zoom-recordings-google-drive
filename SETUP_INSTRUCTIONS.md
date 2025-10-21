# Zoom to Google Drive Python Script - Setup Instructions

Complete step-by-step guide to set up automatic Zoom recording downloads to Google Drive using Python.

## Overview

This Python script will:
- ✅ Download Zoom cloud recordings automatically
- ✅ Handle files of ANY size (3GB, 6GB, even larger)
- ✅ Upload to Google Drive with resumable uploads
- ✅ Track downloaded files to avoid duplicates
- ✅ Can run on schedule (hourly, daily, etc.)

---

## Prerequisites

Before you start, make sure you have:
- ✅ Python 3.8 or higher installed
- ✅ Zoom Workplace Pro account (cloud recording enabled)
- ✅ Google account with Google Drive
- ✅ Admin access to Zoom account
- ✅ Basic command line knowledge

---

## Part 1: Install Python and Dependencies

### Step 1: Check Python Installation

Open a terminal/command prompt and run:

```bash
python3 --version
```

You should see Python 3.8 or higher. If not, download from https://www.python.org/downloads/

### Step 2: Install Required Python Packages

Navigate to the script directory and install dependencies:

```bash
cd /path/to/script/directory
pip3 install -r requirements.txt
```

This will install:
- google-api-python-client (Google Drive API)
- google-auth (Authentication)
- requests (HTTP requests)
- PyYAML (Configuration files)

---

## Part 2: Set Up Zoom API Access

You already have this from the Google Apps Script setup!

### Your Existing Zoom Credentials

You should already have:
- ✅ Zoom Account ID
- ✅ Zoom Client ID
- ✅ Zoom Client Secret

These are the same credentials you used for the Apps Script. If you don't have them, follow these steps:

### Create Zoom Server-to-Server OAuth App

1. **Go to Zoom App Marketplace**
   - Visit: https://marketplace.zoom.us/
   - Click "Develop" → "Build App"

2. **Create Server-to-Server OAuth App**
   - Select "Server-to-Server OAuth"
   - Click "Create"

3. **Fill in App Information**
   - App Name: "Google Drive Recording Sync" (or any name)
   - Company Name: Your name/company
   - Developer Email: Your email
   - Click "Continue"

4. **Copy Credentials**
   - You'll see:
     - Account ID
     - Client ID
     - Client Secret
   - **SAVE THESE** - you'll need them for config.yaml

5. **Add Scopes**
   - Click "Scopes" tab
   - Click "+ Add Scopes"
   - Add these scopes:
     - `recording:read:admin` (View all user recordings)
     - `recording:write:admin` (View and manage all user recordings)
   - Click "Done"

6. **Activate App**
   - Click "Continue"
   - Click "Activate your app"
   - App status should show "Activated"

---

## Part 3: Set Up Google Drive API Access

This is different from the Apps Script! You need a service account.

### Step 1: Create a Google Cloud Project

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click the project dropdown (top left, next to "Google Cloud")
   - Click "NEW PROJECT"
   - Project name: "Zoom to Drive Sync" (or any name)
   - Click "CREATE"
   - Wait for project creation (30 seconds)

3. **Select Your Project**
   - Click the project dropdown again
   - Select your newly created project

### Step 2: Enable Google Drive API

1. **Enable the API**
   - In the search bar at the top, type "Google Drive API"
   - Click "Google Drive API"
   - Click "ENABLE"
   - Wait for it to enable (30 seconds)

### Step 3: Create Service Account

1. **Navigate to Service Accounts**
   - Click the hamburger menu (☰) top left
   - Go to "IAM & Admin" → "Service Accounts"
   - OR search for "Service Accounts" in the search bar

2. **Create Service Account**
   - Click "+ CREATE SERVICE ACCOUNT" (top of page)
   - Service account name: "zoom-drive-sync"
   - Service account ID: (auto-filled)
   - Click "CREATE AND CONTINUE"

3. **Grant Permissions (Optional)**
   - You can skip this step
   - Click "CONTINUE"
   - Click "DONE"

### Step 4: Create Service Account Key

1. **Find Your Service Account**
   - You should see your service account listed
   - Email will be something like: `zoom-drive-sync@your-project.iam.gserviceaccount.com`

2. **Create Key**
   - Click on the service account email
   - Click the "KEYS" tab
   - Click "ADD KEY" → "Create new key"
   - Select "JSON"
   - Click "CREATE"

3. **Save the Key File**
   - A JSON file will download automatically
   - **This is important!** Save it securely
   - Rename it to `google_credentials.json`
   - Move it to the same directory as `zoom_to_drive.py`

### Step 5: Share Google Drive Folder with Service Account

This is critical! The service account needs access to your Drive folder.

1. **Create or Open Your Zoom Recordings Folder**
   - Go to https://drive.google.com/
   - Create a new folder: "Zoom Recordings" (or use existing)
   - Open the folder

2. **Get the Folder ID**
   - Look at the URL in your browser:
   - Example: `https://drive.google.com/drive/folders/1a2b3c4d5e6f7g8h9i0j`
   - The folder ID is the part after `/folders/`: `1a2b3c4d5e6f7g8h9i0j`
   - **SAVE THIS** - you'll need it for config.yaml

3. **Share Folder with Service Account**
   - Click the "Share" button (person icon with +)
   - In the "Add people and groups" field, paste your service account email
   - Example: `zoom-drive-sync@your-project.iam.gserviceaccount.com`
   - Set permission to "Editor"
   - **UNCHECK** "Notify people" (service accounts don't get emails)
   - Click "Share"
   - Click "Share anyway" if warned about sharing outside organization

---

## Part 4: Configure the Script

### Step 1: Create Configuration File

1. **Copy the Template**
   ```bash
   cp config.yaml.template config.yaml
   ```

2. **Edit config.yaml**
   Open `config.yaml` in a text editor and fill in:

   ```yaml
   zoom:
     account_id: "YOUR_ZOOM_ACCOUNT_ID"        # From Part 2
     client_id: "YOUR_ZOOM_CLIENT_ID"          # From Part 2
     client_secret: "YOUR_ZOOM_CLIENT_SECRET"  # From Part 2

   google:
     credentials_file: "google_credentials.json"  # The file from Part 3, Step 4
     folder_id: "YOUR_GOOGLE_DRIVE_FOLDER_ID"     # From Part 3, Step 5

   settings:
     lookback_days: 7  # How many days back to check for recordings
   ```

3. **Verify File Locations**
   Make sure these files are in the same directory:
   - `zoom_to_drive.py`
   - `config.yaml`
   - `google_credentials.json`
   - `requirements.txt`

---

## Part 5: Test the Script

### First Run

1. **Run the Script Manually**
   ```bash
   python3 zoom_to_drive.py
   ```

2. **Watch the Output**
   You should see:
   ```
   ================================================================================
   Starting Zoom to Google Drive sync
   ================================================================================
   Successfully authenticated with Zoom API
   Successfully authenticated with Google Drive API
   Fetching recordings from 2025-10-14 to 2025-10-21
   Found X recording(s)

   [1/X] Processing: Team Meeting (2025-10-20)
     Downloading to shared_screen_2025-10-20T14-30-00Z.mp4 (523.4 MB)
     Downloaded: 50 MB / 523.4 MB
     Downloaded: 100 MB / 523.4 MB
     ...
     Download complete: 523.4 MB
     Uploading to Google Drive: shared_screen_2025-10-20T14-30-00Z.mp4
     Upload progress: 10%
     Upload progress: 20%
     ...
     Upload complete: shared_screen_2025-10-20T14-30-00Z.mp4
     ✓ Successfully processed: shared_screen_2025-10-20T14-30-00Z.mp4

   ================================================================================
   SUMMARY
   ================================================================================
   Successfully processed: X file(s)
   Skipped (already downloaded): 0 file(s)
   Failed: 0 file(s)
   ```

3. **Check Google Drive**
   - Go to your Zoom Recordings folder in Drive
   - You should see folders organized by date and meeting name
   - Files should be inside those folders

### Troubleshooting First Run

**Error: "Configuration file not found"**
- Make sure `config.yaml` exists (not `config.yaml.template`)
- Make sure you're in the correct directory

**Error: "Zoom authentication failed"**
- Check your Zoom credentials in `config.yaml`
- Make sure the Zoom app is activated
- Verify scopes are added

**Error: "Google credentials file not found"**
- Make sure `google_credentials.json` is in the same directory
- Check the filename in `config.yaml` matches exactly

**Error: "Failed to create folder"**
- Make sure you shared the Drive folder with the service account email
- Check that the folder ID in `config.yaml` is correct
- Verify service account has "Editor" permission

**No recordings found**
- Make sure you have cloud recordings from the last 7 days
- Check that recordings are completed (not still processing)
- Verify in Zoom web portal that recordings exist

---

## Part 6: Set Up Automatic Scheduling

Once the script works manually, set it up to run automatically.

### Option A: Cron (Linux/Mac)

1. **Edit Crontab**
   ```bash
   crontab -e
   ```

2. **Add Schedule**

   Run every hour:
   ```bash
   0 * * * * cd /path/to/script && /usr/bin/python3 zoom_to_drive.py >> zoom_sync.log 2>&1
   ```

   Run every 6 hours:
   ```bash
   0 */6 * * * cd /path/to/script && /usr/bin/python3 zoom_to_drive.py >> zoom_sync.log 2>&1
   ```

   Run daily at 2 AM:
   ```bash
   0 2 * * * cd /path/to/script && /usr/bin/python3 zoom_to_drive.py >> zoom_sync.log 2>&1
   ```

3. **Save and Exit**
   - Press `Ctrl+X`, then `Y`, then `Enter` (for nano)
   - Or `:wq` (for vim)

### Option B: Task Scheduler (Windows)

1. **Open Task Scheduler**
   - Press `Win + R`
   - Type `taskschd.msc`
   - Press Enter

2. **Create Basic Task**
   - Click "Create Basic Task" on the right
   - Name: "Zoom to Drive Sync"
   - Description: "Automatically download Zoom recordings"
   - Click "Next"

3. **Set Trigger**
   - Choose "Daily" or "Weekly"
   - Click "Next"
   - Set time (e.g., 2:00 AM)
   - Click "Next"

4. **Set Action**
   - Choose "Start a program"
   - Click "Next"
   - Program/script: `C:\Python3\python.exe` (adjust to your Python path)
   - Add arguments: `zoom_to_drive.py`
   - Start in: `C:\path\to\script\directory`
   - Click "Next"

5. **Finish**
   - Check "Open Properties when I click Finish"
   - Click "Finish"
   - In Properties, check "Run whether user is logged on or not"
   - Click "OK"

### Option C: Run on Cloud Server

For always-on operation, run the script on a cheap cloud server:

**Recommended providers:**
- DigitalOcean ($5/month)
- Linode ($5/month)
- AWS EC2 (free tier for 1 year)

**Setup on server:**
1. Create Ubuntu server
2. SSH into server
3. Install Python: `sudo apt install python3 python3-pip`
4. Upload script files
5. Set up cron job as in Option A

---

## Part 7: Monitoring and Maintenance

### Check Logs

The script creates a log file: `zoom_to_drive.log`

```bash
# View last 50 lines
tail -n 50 zoom_to_drive.log

# Follow log in real-time
tail -f zoom_to_drive.log

# Search for errors
grep ERROR zoom_to_drive.log
```

### Check Download History

The script tracks downloads in: `downloaded_files.json`

```bash
# View downloaded files
cat downloaded_files.json | python3 -m json.tool
```

### Check Disk Space

The script downloads files to `temp_downloads/` folder temporarily:

```bash
# Check disk usage
du -sh temp_downloads/

# Clear temp files (if needed)
rm -rf temp_downloads/*
```

### Update the Script

```bash
# Pull latest version (if using git)
git pull

# Or manually replace zoom_to_drive.py with new version

# Reinstall dependencies if needed
pip3 install -r requirements.txt --upgrade
```

---

## Advanced Configuration

### Change Lookback Period

In `config.yaml`:
```yaml
settings:
  lookback_days: 14  # Check last 14 days instead of 7
```

### Process Specific File Types Only

Edit `zoom_to_drive.py`, find the `process_recordings` function, and add filtering:

```python
# Skip audio-only files
if file_info.get('recording_type') == 'audio_only':
    continue
```

### Custom Folder Naming

Edit the `folder_name` line in `zoom_to_drive.py`:

```python
# Current format: 2025-10-20 - Meeting Name
folder_name = f"{meeting_date} - {sanitize_filename(meeting_topic)}"

# Change to: Meeting Name [2025-10-20]
folder_name = f"{sanitize_filename(meeting_topic)} [{meeting_date}]"

# Or: 2025/10/20-Meeting-Name
folder_name = f"{meeting_date.replace('-', '/')}-{sanitize_filename(meeting_topic)}"
```

---

## Troubleshooting Common Issues

### Script Runs But No Files Download

**Check:**
1. Do you have recordings in the last 7 days?
2. Are they marked as "completed" in Zoom?
3. Check log file for error messages

### Upload Fails for Large Files

**Solution:**
- The script uses resumable uploads
- Check internet connection stability
- Increase timeout in code if needed

### Duplicate Files in Drive

**Check:**
- Is `downloaded_files.json` being preserved between runs?
- Don't delete this file - it tracks what's been downloaded

### Service Account Permission Issues

**Fix:**
1. Go to Google Drive folder
2. Check sharing settings
3. Make sure service account email is listed with "Editor" access
4. Re-share if necessary

### Script Crashes with Memory Error

**For very large files (>10GB) on limited memory:**
- Add swap space to system
- Or run on server with more RAM
- Large file downloads are streaming, so shouldn't use much memory

---

## Security Best Practices

1. **Protect Credentials**
   - Never commit `config.yaml` to git
   - Never commit `google_credentials.json` to git
   - Keep these files private

2. **Rotate Credentials Periodically**
   - Regenerate Zoom app credentials every 6-12 months
   - Create new Google service account key yearly

3. **Limit Service Account Permissions**
   - Only share the specific Drive folder
   - Don't share entire Drive

4. **Monitor Access**
   - Check logs regularly
   - Review Google Cloud audit logs
   - Monitor Zoom app usage

---

## Support and Resources

- **Zoom API Documentation:** https://developers.zoom.us/docs/api/
- **Google Drive API:** https://developers.google.com/drive/api/guides/about-sdk
- **Python Requests:** https://requests.readthedocs.io/
- **Script Logs:** Check `zoom_to_drive.log` for detailed information

---

## Next Steps

1. ✅ Complete Parts 1-5 to get script working
2. ✅ Run manually a few times to verify
3. ✅ Set up automatic scheduling (Part 6)
4. ✅ Monitor for first week to ensure reliability
5. ✅ Adjust schedule/settings as needed

You now have a fully automatic Zoom to Google Drive sync system that handles files of any size!
