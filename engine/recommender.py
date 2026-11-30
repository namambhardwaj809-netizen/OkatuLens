
import re
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class AnimeRecommender:

    def __init__(self, anime_data):

        self.anime_data = anime_data

        self.df = pd.DataFrame(anime_data)

        self.tfidf_matrix = None

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=15000,
            min_df=2,
            ngram_range=(1, 2)
        )

        self.prepare_model()

    def clean_text(self, text):

        if not isinstance(text, str):
            return ""

        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def prepare_model(self):

        if self.df.empty:
            return

        self.df["title"] = (
            self.df["title"].fillna("").astype(str)
        )

        self.df["genres"] = (
            self.df["genres"].fillna("").astype(str)
        )

        self.df["synopsis"] = (
            self.df["synopsis"].fillna("").astype(str)
        )

        self.df["combined_features"] = (
            self.df["title"] + " " +
            (self.df["genres"] + " ") * 3 +
            self.df["synopsis"]
        )

        self.df["combined_features"] = (
            self.df["combined_features"].apply(self.clean_text)
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.df["combined_features"]
        )

        print("Optimised recommendation model trained!")
        print("Anime indexed:", len(self.df))

    def recommend(self, anime_title, limit=10):

        if self.tfidf_matrix is None:
            return []

        matches = self.df[
            self.df["title"].str.lower() == anime_title.lower()
        ]

        if matches.empty:
            return []

        anime_index = matches.index[0]

        query_vector = self.tfidf_matrix[anime_index]

        similarity_scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix
        ).flatten()

        similar_indices = similarity_scores.argsort()[::-1]

        recommendations = []

        for index in similar_indices:

            if index == anime_index:
                continue

            anime = self.anime_data[index].copy()

            anime["similarity"] = round(
                float(similarity_scores[index]) * 100,
                2
            )

            recommendations.append(anime)

            if len(recommendations) >= limit:
                break

        return recommendations

    def recommend_by_genre(self, genre, limit=10):

        if self.df.empty:
            return []

        results = self.df[
            self.df["genres"].str.contains(
                genre,
                case=False,
                na=False,
                regex=False
            )
        ]

        results = results.sort_values(
            by="score",
            ascending=False,
            na_position="last"
        )

        return results.head(limit).to_dict("records")
