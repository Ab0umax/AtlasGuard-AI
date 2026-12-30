#SHOOLD TO MAKE A LIKE FOR THE FILD

from pathlib import Path
from uuid import uuid4
from fastapi import UploadFile, HTTPException
MEDIA_DIR = Path("media")
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 5 * 1024 * 1024


async def upload_media(file: UploadFile):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format"
        )


    filename = f"{uuid4().hex}{extension}"
    file_path = MEDIA_DIR / filename


    size = 0

    try:
        with file_path.open("wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)

                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Image is too large (maximum 5 MB)"
                    )

                buffer.write(chunk)

    except Exception as e:
        print(e)
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

    return {
        "filename": filename,
        "url": f"/media/{filename}",
        "size": size
    }
