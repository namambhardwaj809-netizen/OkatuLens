
import csv
from pathlib import Path

from database.db import initialize_database, save_anime

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "anime.csv"


def import_anime():

    if not CSV_PATH.exists():
        print("ERROR: anime.csv not found!")
        return

    initialize_database()

    anime_list = []
    skipped = 0

    print("Reading anime dataset...")

    with open(
        CSV_PATH,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            try:
                mal_id = int(float(row["mal_id"]))

                title = (
                    row.get("title_english")
                    or row.get("title")
                    or "Unknown"
                )

                synopsis = row.get("synopsis") or ""

                image_url = (
                    row.get("image_jpg_large_url")
                    or row.get("image_jpg_url")
                    or ""
                )

                score_value = row.get("score", "").strip()
                score = float(score_value) if score_value else None

                episodes_value = row.get("episodes", "").strip()
                episodes = (
                    int(float(episodes_value))
                    if episodes_value else None
                )

                genres = row.get("genres") or ""

                anime = {
                    "mal_id": mal_id,
                    "title": title,
                    "synopsis": synopsis,
                    "image_url": image_url,
                    "score": score,
                    "genres": genres,
                    "anime_type": row.get("type") or "Unknown",
                    "episodes": episodes
                }

                anime_list.append(anime)

            except (ValueError, TypeError, KeyError):
                skipped += 1
                continue

            if len(anime_list) >= 500:
                save_anime(anime_list)
                anime_list.clear()

    if anime_list:
        save_anime(anime_list)

    print("\nIMPORT COMPLETE!")
    print("Skipped records:", skipped)
    print("Database location:", BASE_DIR / "data" / "okatulens.db")


if __name__ == "__main__":
    import_anime()
