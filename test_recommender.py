
from database.db import get_all_anime
from engine.recommender import AnimeRecommender


rows = get_all_anime()

anime_data = [
    {
        "mal_id": row[0],
        "title": row[1] or "Unknown",
        "synopsis": row[2] or "",
        "image_url": row[3] or "",
        "score": row[4],
        "genres": row[5] or "",
        "anime_type": row[6] or "Unknown",
        "episodes": row[7]
    }
    for row in rows
]

model = AnimeRecommender(anime_data)

results = model.recommend("Death Note", limit=5)

print("\nRECOMMENDATIONS:\n")

for anime in results:
    print(
        anime["title"],
        "| Similarity:",
        anime["similarity"], "%"
    )

