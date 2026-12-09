import mimetypes
from pathlib import Path
from uuid import UUID

from shared.database import get_user_supabase_client


# Supabase Storage configuration
BUCKET_NAME = "ca-sphere-documents"


# Allowed file extensions
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".csv",
    ".xlsx",
    ".xls",
    ".txt"
}


def validate_file(file_path):
    """Validate file existence and extension."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file format: {path.suffix}")

    return path


def validate_user_id(user_id):
    """Ensure the supplied user ID is a valid UUID."""

    try:
        return str(UUID(str(user_id)))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid user ID.")


def validate_storage_path(storage_path, user_id):
    """Ensure the file belongs to the authenticated user's folder."""

    user_id = validate_user_id(user_id)

    storage_path = storage_path.replace("\\", "/").lstrip("/")

    parts = Path(storage_path).parts

    if (
        not parts
        or parts[0] != user_id
        or ".." in parts
        or len(parts) < 2
    ):
        raise ValueError("Invalid storage path or unauthorized user folder.")

    return storage_path


def upload_file(file_path, user_id, access_token, destination_path=None):
    """Upload a file into the authenticated user's folder."""

    path = validate_file(file_path)
    user_id = validate_user_id(user_id)

    if destination_path is None:
        destination_path = path.name

    destination_path = destination_path.replace("\\", "/").lstrip("/")

    if ".." in Path(destination_path).parts:
        raise ValueError("Invalid storage destination path.")

    # Prevent users from selecting another user's folder.
    if Path(destination_path).parts[0] == user_id:
        storage_path = destination_path
    else:
        storage_path = f"{user_id}/{destination_path}"

    storage_path = validate_storage_path(storage_path, user_id)

    supabase = get_user_supabase_client(access_token)

    content_type, _ = mimetypes.guess_type(path.name)

    if content_type is None:
        content_type = "application/octet-stream"

    with open(path, "rb") as file:
        supabase.storage.from_(BUCKET_NAME).upload(
            path=storage_path,
            file=file,
            file_options={
                "content-type": content_type,
                "upsert": "false"
            }
        )

    return {
        "success": True,
        "file_name": path.name,
        "storage_path": storage_path,
        "bucket": BUCKET_NAME,
        "message": "File uploaded successfully"
    }


def download_file(storage_path, destination_path, user_id, access_token):
    """Download a file belonging to the authenticated user."""

    storage_path = validate_storage_path(storage_path, user_id)

    supabase = get_user_supabase_client(access_token)

    response = (
        supabase.storage
        .from_(BUCKET_NAME)
        .download(storage_path)
    )

    destination = Path(destination_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with open(destination, "wb") as file:
        file.write(response)

    return {
        "success": True,
        "storage_path": storage_path,
        "downloaded_to": str(destination)
    }


def delete_file(storage_path, user_id, access_token):
    """Delete a file belonging to the authenticated user."""

    storage_path = validate_storage_path(storage_path, user_id)

    supabase = get_user_supabase_client(access_token)

    supabase.storage.from_(BUCKET_NAME).remove([storage_path])

    return {
        "success": True,
        "storage_path": storage_path,
        "message": "File deleted successfully"
    }


def create_signed_url(storage_path, user_id, access_token, expires_in=300):
    """Generate a temporary signed URL for the authenticated user's file."""

    storage_path = validate_storage_path(storage_path, user_id)

    if not isinstance(expires_in, int) or not 1 <= expires_in <= 3600:
        raise ValueError("Signed URL expiry must be between 1 and 3600 seconds.")

    supabase = get_user_supabase_client(access_token)

    response = (
        supabase.storage
        .from_(BUCKET_NAME)
        .create_signed_url(storage_path, expires_in)
    )

    return response