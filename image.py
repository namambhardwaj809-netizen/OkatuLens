import requests
from PIL import Image
from io import BytesIO
from pathlib import Path

from config import POSTER_DIR


def get_poster(mal_id, image_url):

    poster_path = POSTER_DIR / f"{mal_id}.jpg"

    if poster_path.exists():
        return Image.open(poster_path)

    if not image_url:
        return None

    try:

        response = requests.get(
            image_url,
            timeout=15
        )

        response.raise_for_status()

        image = Image.open(
            BytesIO(response.content)
        ).convert("RGB")

        image.save(poster_path, "JPEG")

        return image

    except Exception as error:

        print("Poster loading error:", error)

        return None