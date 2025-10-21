# Quick Start Guide - 15 Minutes to Running

Get the Zoom to Google Drive sync running in 15 minutes. For detailed instructions, see [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md).

## 1. Install Python Dependencies (2 minutes)

```bash
cd /path/to/script/directory
pip3 install -r requirements.txt
```

## 2. Get Zoom Credentials (5 minutes)

**You already have these from the Apps Script setup!**

If not:

1. Go to https://marketplace.zoom.us/
2. Click "Develop" → "Build App" → "Server-to-Server OAuth"
3. Fill in app name, save these values:
   - Account ID
   - Client ID
   - Client Secret
4. Add scopes: `recording:read:admin`, `recording:write:admin`
5. Activate the app

## 3. Set Up Google Service Account (5 minutes)

### Create Service Account

1. Go to https://console.cloud.google.com/
2. Create new project: "Zoom Drive Sync"
3. Enable "Google Drive API"
4. Go to "IAM & Admin" → "Service Accounts"
5. Create service account: "zoom-drive-sync"
6. Click on it → "Keys" tab → "Add Key" → "Create new key" → JSON
7. Download the JSON file
8. Save it as `google_credentials.json` in the script directory

### Share Drive Folder

1. Go to https://drive.google.com/
2. Create folder: "Zoom Recordings"
3. Copy the folder ID from URL: `https://drive.google.com/drive/folders/FOLDER_ID_HERE`
4. Click "Share" on the folder
5. Paste your service account email (from the JSON file, looks like `zoom-drive-sync@project.iam.gserviceaccount.com`)
6. Set to "Editor"
7. Uncheck "Notify people"
8. Click "Share"

## 4. Configure Script (2 minutes)

```bash
cp config.yaml.template config.yaml
```

Edit `config.yaml`:

```yaml
zoom:
  account_id: "YOUR_ZOOM_ACCOUNT_ID"       # From step 2
  client_id: "YOUR_ZOOM_CLIENT_ID"          # From step 2
  client_secret: "YOUR_ZOOM_CLIENT_SECRET"  # From step 2

google:
  credentials_file: "google_credentials.json"  # Downloaded in step 3
  folder_id: "YOUR_FOLDER_ID"                  # From step 3

settings:
  lookback_days: 7
```

## 5. Test Run (1 minute)

```bash
python3 zoom_to_drive.py
```

You should see:
- "Successfully authenticated with Zoom API"
- "Successfully authenticated with Google Drive API"
- Downloads and uploads happening
- Files appearing in your Google Drive folder

## 6. Set Up Automatic Schedule (Optional)

### Linux/Mac

```bash
crontab -e
```

Add this line to run daily at 2 AM:

```bash
0 2 * * * cd /path/to/script && python3 zoom_to_drive.py >> zoom_sync.log 2>&1
```

### Windows

1. Open Task Scheduler
2. Create Basic Task → "Zoom Drive Sync"
3. Trigger: Daily at 2:00 AM
4. Action: Start a program
   - Program: `C:\Python3\python.exe`
   - Arguments: `zoom_to_drive.py`
   - Start in: `C:\path\to\script`

## Done!

Your Zoom recordings will now automatically download to Google Drive, including large 3-6GB files.

## Verify It's Working

1. Check the folder in Google Drive
2. Look at `zoom_to_drive.log` for details
3. Check `downloaded_files.json` to see tracking

## Troubleshooting

**"Zoom authentication failed"**
- Check credentials in config.yaml
- Make sure Zoom app is activated

**"Google credentials file not found"**
- Make sure `google_credentials.json` is in the same directory
- Check the filename matches exactly

**"Failed to create folder"**
- Make sure you shared the Drive folder with the service account email
- Check the folder ID is correct

**No recordings found**
- Make sure you have recordings from the last 7 days
- Check they're marked as "completed" in Zoom

## Files You Need

Your directory should look like this:

```
zoom-to-drive/
├── zoom_to_drive.py
├── requirements.txt
├── config.yaml                    ← You create this
├── config.yaml.template
├── google_credentials.json        ← You download this
├── README.md
├── SETUP_INSTRUCTIONS.md
├── QUICKSTART.md
├── zoom_to_drive.log              ← Auto-created when run
├── downloaded_files.json          ← Auto-created when run
└── temp_downloads/                ← Auto-created when run
```

## What Happens When It Runs

1. Connects to Zoom API
2. Gets list of recordings from last 7 days
3. For each recording:
   - Downloads to `temp_downloads/`
   - Uploads to Google Drive
   - Deletes from `temp_downloads/`
   - Tracks in `downloaded_files.json`
4. Skips files already downloaded
5. Logs everything to `zoom_to_drive.log`

## Performance

- **3GB file:** ~30 minutes
- **6GB file:** ~60 minutes
- **Multiple small files:** ~5 minutes total

*Depends on your internet speed*

## Next Steps

- Let it run for a week to verify reliability
- Check logs occasionally: `tail -f zoom_to_drive.log`
- Adjust schedule if needed
- See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for advanced configuration

---

**Need help?** See the full [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for detailed troubleshooting.
