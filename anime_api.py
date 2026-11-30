import requests
import time

from database.db import (
    initialize_database,
    save_anime,
    get_all_anime
)

BASE_URL = "https://api.jikan.moe/v4"
TIMEOUT = 10


def _format_anime(item):
    return {
        "mal_id": item.get("mal_id"),
        "title": item.get("title") or "Unknown",
        "synopsis": item.get("synopsis") or "",
        "image_url": (
            item.get("images", {})
            .get("jpg", {})
            .get("large_image_url", "")
        ),
        "score": item.get("score"),
        "genres": ", ".join(
            genre["name"] for genre in item.get("genres", [])
        ),
        "anime_type": item.get("type") or "Unknown",
        "episodes": item.get("episodes")
    }


def _get_cached_anime():
    try:
        initialize_database()
        rows = get_all_anime()

        return [
            {
                "mal_id": row[0],
                "title": row[1],
                "synopsis": row[2],
                "image_url": row[3],
                "score": row[4],
                "genres": row[5],
                "anime_type": row[6],
                "episodes": row[7]
            }
            for row in rows
        ]

    except Exception as error:
        print("Database fallback error:", error)
        return []


def _save_to_cache(anime_list):
    if not anime_list:
        return

    try:
        initialize_database()
        save_anime(anime_list)
        print("Anime saved to local database!")

    except Exception as error:
        print("Database save error:", error)


def _request_data(endpoint, params):

    url = f"{BASE_URL}/{endpoint}"

    for attempt in range(2):

        try:
            response = requests.get(
                url,
                params=params,
                timeout=TIMEOUT
            )

            response.raise_for_status()

            return response.json().get("data", [])

        except (requests.RequestException, ValueError) as error:

            print(f"API attempt {attempt + 1} failed:", error)

            if attempt == 0:
                time.sleep(2)

    return None


def fetch_top_anime(pages=2):

    anime_list = []

    for page in range(1, pages + 1):

        data = _request_data(
            "top/anime",
            {
                "page": page,
                "limit": 25,
                "sfw": "true"
            }
        )

        if data is None:
            print("API unavailable. Loading local anime database.")
            return anime_list or _get_cached_anime()

        anime_list.extend(
            _format_anime(item) for item in data
        )

        if page < pages:
            time.sleep(1.2)

    if anime_list:
        _save_to_cache(anime_list)

    return anime_list


def search_anime(query):

    query = query.strip()

    if not query:
        return []

    data = _request_data(
        "anime",
        {
            "q": query,
            "limit": 25,
            "sfw": "true"
        }
    )

    if data is None:
        print("Searching local database instead.")

        cached = _get_cached_anime()

        return [
            anime for anime in cached
            if query.lower() in anime["title"].lower()
        ]

    anime_list = [
        _format_anime(item) for item in data
    ]

    if anime_list:
        _save_to_cache(anime_list)

    return anime_list