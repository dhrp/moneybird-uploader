# Moneybird Uploader

Turn any folder into an automatic invoice dropzone with zero clicks. Moneybird Uploader watches a folder and instantly uploads any new files to your Moneybird inbox. No more manual uploads, no more forgetting invoices—just save files to a folder and let Moneybird's AI handle the rest.

## 🚀 Automatic Uploads on Save

The star feature: **upload anything the moment it lands in a folder**.

1. **Install the uploader** once
2. **Point a folder to watch**
3. **Save invoices → automatically uploaded**

No waiting for email, no remembering to drag-and-drop, no web interface clicking. Set it up once and it works forever.

## How It Works

✨ **Watch a Folder** → 📤 **Auto-upload Files** → 🧠 **Moneybird Recognizes Invoice Data** → 📋 **Review in Moneybird Web**
### 1. macOS: Add a Folder Action (Recommended)

#### Step 1: Install the Tool
Run the install script to set up pipx (if needed) and install the tool:
```bash
./macos/install.sh
```

This will:
- Install pipx if missing
- Install moneybird-upload in an isolated environment
- Set up your Moneybird credentials

#### Step 2: Create a Folder Action in Automator
1. Open **Automator** → New Document → **Folder Action**
2. Set folder to your invoice dropzone
3. Add a **Run Shell Script** action:
   ```bash
   #!/bin/bash
   ~/.local/bin/moneybird-upload "$@"
   ```
4. Save as "Upload invoices to Moneybird"

🎉 **Done!** Now any file dropped into that folder is instantly uploaded.

#### Folder Action Script (Ready to Use)

For convenience, a ready-made script is included:
```bash
# Copy this into your Automator action
#!/bin/bash
UPLOAD_BIN="~/.local/bin/moneybird-upload"
CONFIG_DIR="~/.config/moneybird-upload"
LOG="$CONFIG_DIR/upload.log"

mkdir -p "$CONFIG_DIR"

for f in "$@"; do
  [ -f "$f" ] || continue
  echo "$(date '+%Y-%m-%d %H:%M:%S') uploading: $f" >>"$LOG"
  if "$UPLOAD_BIN" "$f" >>"$LOG" 2>&1; then
    notify-send "Moneybird upload" "$(basename "$f") is uploaded to Moneybird"
  else
    notify-send "Moneybird upload" "Upload FAILED: $(basename "$f") - see upload.log"
  fi
done
```

### 2. Windows & Linux: Use the Python Package

The folder-watching is macOS-focused, but the core **upload engine works everywhere**:

```bash
# Install the Python package
pip install moneybird-upload
# or (recommended for isolation)
pipx install moneybird-upload

# Then use it in any script
moneybird-upload /path/to/invoice.pdf
# or from Python
from moneybird_upload import main
main(['/path/to/invoice.pdf'])
```

### 3. All Platforms: Direct CLI Usage

```bash
# Upload a single invoice
moneybird-upload invoice.pdf

# Batch upload all PDFs in a directory
for file in *.pdf; do moneybird-upload "$file"; done
```

## Supported File Types

Moneybird accepts most common invoice formats:
- ✅ PDF (best quality for OCR)
- ✅ JPG / JPEG
- ✅ PNG
- ✅ TIFF
- ✅ WebP
- Any file Moneybird’s API recognizes

## Configuration

All settings live in `~/.config/moneybird-uploader/.env` (created automatically by the install script):

```bash
# Required
MONEYBIRD_ACCESS_TOKEN=your-api-token-from-moneybird-settings
MONEYBIRD_ADMINISTRATION_ID=yours-administration-id

# Optional
MONEYBIRD_API_BASE=https://moneybird.com/api/v2  # custom endpoint
```

🔐 **Get your credentials:**
- **API Token:** Moneybird → Settings → **Administration ID & Tokens**
- **Administration ID:** Moneybird → Settings → **Show Administration ID**

## 💡 Pro Tips

### Clean Up Uploaded Files
After successful upload, automatically move files out of the watched folder:

```bash
# Enhanced folder action script snippet
if moneybird-upload "$@" >/dev/null 2>&1; then
  mv "$@" ~/Dropbox/UploadedInvoices/  # organize uploaded files
fi
```

### Hook into Existing Workflows

- **Dropbox / Google Drive:** Point the folder action to a synced cloud folder
- **Email attachments:** Set up a rule to save attachments to your upload folder
- **Scanner software:** Configure your scanner to save directly to the upload folder

### Advanced: Rate Limiting
Moneybird has API rate limits. The tool automatically retries if you hit 429 errors:
- Max 3 retries with exponential backoff
- Configurable via `MAX_RETRIES_ON_429` in code

## File Structure

```
moneybird-uploader/
├── LICENSE                    ← MIT License
├── README.md                  ← You are here 👋
├── pyproject.toml             ← Python package config
├── src/
│   └── moneybird_upload/      ← Core upload logic ⭐
│       └── __init__.py        ← Single file + CLI
└── macos/
    ├── install.sh             ← One-time setup helper
    └── folder-action.sh        ← Ready-made Automator script
```

## Troubleshooting

❌ **File not uploading?**
- Check `~/.config/moneybird-uploader/.env` for typos
- Ensure your API token has `documents` scope
- Verify your administration ID is correct

❌ **Getting rate limited (429)?**
- Files will automatically retry 3 times
- Avoid uploading hundreds of files simultaneously

❌ **Permission denied?**
- Run `chmod +x ~/.local/bin/moneybird-upload`
- Ensure `~/.config/moneybird-uploader/.env` is readable

❌ **`OSError: [Errno 11] Resource deadlock avoided`?**
- Usually means a cloud-synced file (Dropbox/iCloud/OneDrive) is still a placeholder or still downloading
- Mark the file/folder as "Available offline" first, then retry
- Newer versions of this tool auto-retry file reads before upload

## License & Support

**MIT License** – free to use and modify.

Found a bug? Want a Windows folder watcher? [Open an issue](https://github.com/your-username/moneybird-uploader/issues) or [send a PR](https://github.com/your-username/moneybird-uploader/pulls).

Built with ❤️ for Moneybird enthusiasts everywhere.