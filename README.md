# 🎌 OkatuLens — Anime Recommendation System

**Your Personal Anime Discovery Universe**

OkatuLens is a Python-based anime recommendation application designed to help users discover anime based on content similarity. It uses Natural Language Processing (NLP) and machine learning techniques to analyse anime information and generate relevant recommendations.

## ✨ Features

- **Anime Discovery:** Explore anime from the available dataset.
- **Content-Based Recommendations:** Discover similar anime using TF-IDF and cosine similarity.
- **Genre-Based Recommendations:** Find anime based on genre preferences.
- **Favourites & Watchlist:** Organise anime you want to save or watch.
- **Desktop Interface:** Interactive graphical interface built with CustomTkinter.
- **Local Database:** Store anime information and application data using SQLite.
- **API Integration:** Retrieve anime information using the Jikan API.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Graphical user interface |
| SQLite | Database management |
| Pandas | Dataset processing |
| Scikit-learn | Machine learning |
| TF-IDF | Text feature extraction |
| Cosine Similarity | Anime similarity calculation |
| Pillow | Image processing |
| Requests | API integration |

## 🧠 Recommendation Algorithm

OkatuLens uses a content-based filtering approach.

1. Anime information such as titles, genres and synopses is collected.
2. Text data is cleaned and preprocessed.
3. TF-IDF converts textual information into numerical feature vectors.
4. Cosine similarity measures the similarity between anime.
5. The system ranks and displays the most similar anime.

The recommendation score represents content similarity, not a probability that a user will enjoy an anime.

## 📁 Project Structure

```text
OkatuLens/
│
├── database/
│   └── db.py
│
├── engine/
│   ├── __init__.py
│   └── recommender.py
│
├── data/
│   ├── anime.csv
│   ├── okatulens.db
│   └── posters/
│
├── anime_api.py
├── config.py
├── image.py
├── import_dataset.py
├── inspect_db.py
├── main.py
├── main copy.py
├── requirements.txt
├── test_recommender.py
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/namambhardwaj809-netizen/OkatuLens.git
```

### 2. Open the project folder

```bash
cd OkatuLens
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Prepare the dataset

Place the required anime dataset at:

```text
data/anime.csv
```

The dataset and local database are not included in this repository.

### 7. Run the application

```bash
python main.py
```

## 🔮 Future Improvements

- Improved personalised recommendation techniques.
- Enhanced user preference analysis.
- More advanced anime filtering options.
- Additional automated testing.
- Improved recommendation accuracy.

## 👩‍💻 Author

**Namam Bhardwaj**

B.Tech — Computer Science Engineering  
Data Science & Machine Learning

GitHub: [namambhardwaj809-netizen](https://github.com/namambhardwaj809-netizen)

---

*OkatuLens — Discover your next favourite anime!*
