APP_NAME = "OKATULENS"
TAGLINE = "Your Personal Anime Discovery Universe"

BG = "#0B0912"
SIDEBAR = "#100D19"
CARD = "#191423"
CARD_HOVER = "#251C35"

PURPLE = "#A78BFA"
PINK = "#E9A8D4"

WHITE = "#F8F5FF"
MUTED = "#A49AAF"

FONT_MAIN = "Segoe UI"
FONT_TITLE = "Georgia"
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "okatulens.db"
POSTER_DIR = DATA_DIR / "posters"

DATA_DIR.mkdir(exist_ok=True)
POSTER_DIR.mkdir(exist_ok=True)