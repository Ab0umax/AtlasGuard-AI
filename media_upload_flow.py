from pathlib import Path
import mimetypes
from fastapi.testclient import TestClient

from test_upload_app import app

# ضع هنا مسار الصورة الفعلي على جهازك
IMAGE_PATH = Path(r"media\image.jpg")
UPLOAD_ENDPOINT = "/test-upload"


def get_url_from_image_path(image_path: Path) -> str:
    if not image_path.exists() or not image_path.is_file():
        raise FileNotFoundError(f"الصورة غير موجودة في المسار: {image_path}")

    mime_type, _ = mimetypes.guess_type(image_path.name)
    content_type = mime_type or "application/octet-stream"

    client = TestClient(app)
    with image_path.open("rb") as image_file:
        response = client.post(
            UPLOAD_ENDPOINT,
            files={"file": (image_path.name, image_file, content_type)},
        )

    if response.status_code != 200:
        raise RuntimeError(f"فشل الرفع ({response.status_code}): {response.text}")

    data = response.json()
    return data["url"]


if __name__ == "__main__":
    media_url = get_url_from_image_path(IMAGE_PATH)
    # إذا أردت الرابط الكامل مع المضيف المحلي:
    full_url = f"http://127.0.0.1:8000{media_url}"
    print("URL:", media_url)
    print("Full URL:", full_url)