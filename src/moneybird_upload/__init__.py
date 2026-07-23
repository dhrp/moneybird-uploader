"""Upload an invoice file to the Moneybird inbox (typeless documents).

Usage:
    moneybird-upload <invoice-file>

The document lands in the Moneybird inbox, just like documents that are
emailed to Moneybird or added via the bulk uploader. Moneybird runs its
automatic recognition on it; you review the result in the web app.

Configuration is read from the environment, or from a .env file (default:
~/.config/moneybird-upload/.env, override with MONEYBIRD_UPLOAD_CONFIG):

    MONEYBIRD_ACCESS_TOKEN       personal API token (scope: documents)
    MONEYBIRD_ADMINISTRATION_ID  id of the administration
"""

import argparse
import errno
import json
import mimetypes
import os
import sys
import time
from pathlib import Path

import requests

API_BASE = os.environ.get("MONEYBIRD_API_BASE", "https://moneybird.com/api/v2")
MAX_RETRIES_ON_429 = 3
MAX_FILE_READ_RETRIES = 5


class MoneybirdError(Exception):
    pass


def config_path() -> Path:
    override = os.environ.get("MONEYBIRD_UPLOAD_CONFIG")
    if override:
        return Path(override)
    return Path.home() / ".config" / "moneybird-upload" / ".env"


def load_dotenv(path: Path) -> None:
    """Set variables from a .env file, without overriding existing env vars."""
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value


def get_config() -> tuple[str, str]:
    token = os.environ.get("MONEYBIRD_ACCESS_TOKEN")
    administration_id = os.environ.get("MONEYBIRD_ADMINISTRATION_ID")
    missing = []
    if not token:
        missing.append("MONEYBIRD_ACCESS_TOKEN")
    if not administration_id:
        missing.append("MONEYBIRD_ADMINISTRATION_ID")
    if missing:
        raise MoneybirdError(
            "Missing configuration: "
            + ", ".join(missing)
            + f"\nAdd them to {config_path()}, e.g.:\n"
            + "\n".join(f"{name}=..." for name in missing)
        )
    return token, administration_id


def request_with_retry(session: requests.Session, method: str, url: str, **kwargs) -> requests.Response:
    for attempt in range(MAX_RETRIES_ON_429 + 1):
        try:
            response = session.request(method, url, timeout=60, **kwargs)
        except requests.RequestException as exc:
            raise MoneybirdError(f"Could not reach Moneybird: {exc}") from exc
        if response.status_code != 429:
            return response
        if attempt == MAX_RETRIES_ON_429:
            return response
        retry_after = int(response.headers.get("Retry-After", "5"))
        print(f"Rate limited by Moneybird, retrying in {retry_after}s...", file=sys.stderr)
        time.sleep(retry_after)
    return response  # unreachable, keeps type checkers happy


def check_response(response: requests.Response, action: str) -> None:
    if response.status_code < 300:
        return
    hints = {
        401: "check MONEYBIRD_ACCESS_TOKEN",
        402: "account limit reached or no access, check your Moneybird subscription",
        404: "check MONEYBIRD_ADMINISTRATION_ID",
        422: "the file or request was rejected",
        429: "rate limited, try again later",
    }
    hint = hints.get(response.status_code, "")
    body = response.text.strip()
    message = f"{action} failed: HTTP {response.status_code}"
    if hint:
        message += f" ({hint})"
    if body:
        message += f"\nMoneybird says: {body}"
    raise MoneybirdError(message)


def create_typeless_document(session: requests.Session, administration_id: str) -> str:
    url = f"{API_BASE}/{administration_id}/documents/typeless_documents.json"
    response = request_with_retry(session, "POST", url, json={"typeless_document": {}})
    check_response(response, "Creating the inbox document")
    return str(response.json()["id"])


def read_file_bytes_with_retry(file_path: Path) -> bytes:
    """Read a file with retry for transient cloud-sync/read-lock errors."""
    retryable_errnos = {errno.EAGAIN, errno.EDEADLK}
    last_error: OSError | None = None

    for attempt in range(MAX_FILE_READ_RETRIES + 1):
        try:
            return file_path.read_bytes()
        except OSError as exc:
            last_error = exc
            if exc.errno not in retryable_errnos or attempt == MAX_FILE_READ_RETRIES:
                break
            sleep_for = 1 + attempt
            print(
                f"File not ready yet ({file_path.name}), retrying in {sleep_for}s...",
                file=sys.stderr,
            )
            time.sleep(sleep_for)

    if last_error is not None and last_error.errno in retryable_errnos:
        raise MoneybirdError(
            "Could not read the file for upload after multiple retries. "
            "If this file is in Dropbox/iCloud/OneDrive, make sure it is fully downloaded "
            f"to this Mac first: {file_path}"
        ) from last_error

    if last_error is not None:
        raise MoneybirdError(f"Could not read file {file_path}: {last_error}") from last_error

    raise MoneybirdError(f"Could not read file {file_path}")


def upload_attachment(
    session: requests.Session, administration_id: str, document_id: str, file_path: Path
) -> None:
    url = f"{API_BASE}/{administration_id}/documents/typeless_documents/{document_id}/attachments.json"
    content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_bytes = read_file_bytes_with_retry(file_path)
    files = {"file": (file_path.name, file_bytes, content_type)}
    response = request_with_retry(session, "POST", url, files=files)
    check_response(response, "Uploading the attachment")


def delete_typeless_document(session: requests.Session, administration_id: str, document_id: str) -> None:
    url = f"{API_BASE}/{administration_id}/documents/typeless_documents/{document_id}.json"
    response = request_with_retry(session, "DELETE", url)
    if response.status_code >= 300:
        print(
            f"Warning: could not clean up empty document {document_id} "
            f"(HTTP {response.status_code}); please remove it in Moneybird.",
            file=sys.stderr,
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upload an invoice file to the Moneybird inbox (typeless documents)."
    )
    parser.add_argument("file", type=Path, help="path to the invoice file (PDF, JPG, PNG, ...)")
    args = parser.parse_args()

    file_path = args.file
    if not file_path.is_file():
        parser.error(f"file not found: {file_path}")
    if file_path.stat().st_size == 0:
        parser.error(f"file is empty: {file_path}")

    load_dotenv(config_path())

    try:
        token, administration_id = get_config()
        session = requests.Session()
        session.headers["Authorization"] = f"Bearer {token}"

        document_id = create_typeless_document(session, administration_id)
        try:
            upload_attachment(session, administration_id, document_id, file_path)
        except MoneybirdError:
            # Avoid leaving an empty document behind in the inbox.
            delete_typeless_document(session, administration_id, document_id)
            raise
    except MoneybirdError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps({"document_id": document_id, "file": file_path.name}))
    print(
        "Uploaded to the Moneybird inbox. Moneybird processes it automatically; "
        "open Moneybird -> Documents -> Inbox to review the recognized fields."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
