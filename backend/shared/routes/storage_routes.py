import os
import tempfile
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)
from fastapi.responses import Response

from shared.authentication import get_current_user_context

from shared.storage import (
    upload_file,
    download_file,
    delete_file,
    create_signed_url
)


router = APIRouter(
    prefix="/api/storage",
    tags=["Secure File Storage"]
)


ALLOWED_EXTENSIONS = {
    ".pdf", ".csv", ".xlsx", ".xls", ".txt"
}

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


# ----------------------------------
# 1. UPLOAD DOCUMENT
# ----------------------------------

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    temp_path = None

    try:
        if not file.filename:
            raise HTTPException(400, "Filename is required.")

        filename = Path(file.filename).name

        if Path(filename).suffix.lower() not in ALLOWED_EXTENSIONS:
            raise HTTPException(400, "Unsupported file format.")

        file_content = await file.read()

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(413, "Maximum file size is 20 MB.")

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=Path(filename).suffix
        ) as temp_file:
            temp_file.write(file_content)
            temp_path = temp_file.name

        result = upload_file(
            file_path=temp_path,
            user_id=context["user"]["id"],
            access_token=context["access_token"],
            destination_path=filename
        )

        return result

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document upload failed."
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


# ----------------------------------
# 2. DOWNLOAD DOCUMENT
# ----------------------------------

@router.get("/download")
def download_document(
    storage_path: str,
    context: dict = Depends(get_current_user_context)
):
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name

        download_file(
            storage_path=storage_path,
            destination_path=temp_path,
            user_id=context["user"]["id"],
            access_token=context["access_token"]
        )

        with open(temp_path, "rb") as file:
            content = file.read()

        filename = Path(storage_path).name

        return Response(
            content=content,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Document download failed. Check the storage path and permissions."
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# ----------------------------------
# 3. DELETE DOCUMENT
# ----------------------------------

@router.delete("/delete")
def remove_document(
    storage_path: str,
    context: dict = Depends(get_current_user_context)
):
    try:
        return delete_file(
            storage_path=storage_path,
            user_id=context["user"]["id"],
            access_token=context["access_token"]
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Document deletion failed."
        )


# ----------------------------------
# 4. GENERATE SIGNED URL
# ----------------------------------

@router.get("/signed-url")
def get_document_signed_url(
    storage_path: str,
    context: dict = Depends(get_current_user_context)
):
    try:
        result = create_signed_url(
            storage_path=storage_path,
            user_id=context["user"]["id"],
            access_token=context["access_token"],
            expires_in=300
        )

        return {
            "success": True,
            "message": "Signed URL generated successfully.",
            "expires_in": 300,
            "result": result
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Signed URL generation failed."
        )