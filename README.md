# Moneybird Uploader

Turn any folder into an automatic invoice dropzone with zero clicks. Moneybird Uploader watches a folder and instantly uploads any new files to your Moneybird inbox. No more manual uploads, no more forgetting invoices—just save files to a folder and let Moneybird's AI handle the rest.

It’s the fastest way to integrate Moneybird into your existing workflow.

```bash
# Add files to the folder → they’re instantly uploaded
save invoice_001.pdf to ~/Dropbox/UploadToMoneybird/
📁 invoice_001.pdf → ✅ uploaded to Moneybird inbox
```

## 🚀 Automatic Uploads on Save

The star feature: **upload anything the moment it lands in a folder**.

1. **Install the uploader** once
2. **Point a folder to watch**
3. **Save invoices → automatically uploaded**

No waiting for email, no remembering to drag-and-drop, no web interface clicking. Set it up once and it works forever.

![Automatic folder watching in action](https://placehold.co/800x400?text=Hot+Folder+Magic)

## How It Works

✨ **Watch a Folder** → 📤 **Auto-upload Files** → 🧠 **Moneybird Recognizes Invoice Data** → 📋 **Review in Moneybird Web**

### 1. macOS: Add a Folder Action

```bash
# Install once to get the moneybird-upload command with pipx
export PIPX_HOME=/usr/local/pyenv/versions/pipx_bins
curl -sSL https://install.python-poetry.org | python3 -  # if you don't have pipx yet
pipx install --force ./  # or use your preferred installation method

# Configure Moneybird credentials
mkdir -p ~/.config/moneybird-uploader
./macos/install.sh  # sets up config and permissions
```

Then create a Folder Action in macOS Automator:

1. Open **Automator** → New Document → **Folder Action**
2. Set folder to your invoice dropzone
3. Add a **Run Shell Script** action:
   ```bash
   #!/bin/bash
   ~/.local/bin/moneybird-upload "$@"
   ```
4. Save as "Upload invoices to Moneybird"

🎉 **Done!** Now any file dropped into that folder is instantly uploaded.

### 2. Windows & Linux: Use The Python Package

The folder-watching is macOS-focused, but the core **upload engine works everywhere**:

```bash
# Everyone can install the Python package
pip install moneybird-upload
# or
pipx install moneybird-upload  # recommended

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

All settings live in `~/.config/moneybird-uploader/.env` (create it if missing):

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

## 📦 Package Management

For best results, install with **pipx** (best for isolation):

```bash
# Install pipx if you don't have it
curl -sSL https://install.python-poetry.org | python3 -  # or use Homebrew: brew install pipx
pipx ensurepath

# Install Moneybird Uploader
git clone https://github.com/your-username/moneybird-uploader.git
cd moneybird-uploader
pipx install .

# Or directly from GitHub
pipx install git+https://github.com/your-username/moneybird-uploader.git
```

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

## License & Support

**MIT License** – free to use and modify.

Found a bug? Want a Windows folder watcher? [Open an issue](https://github.com/your-username/moneybird-uploader/issues) or [send a PR](https://github.com/your-username/moneybird-uploader/pulls).

Built with ❤️ for Moneybird enthusiasts everywhere.