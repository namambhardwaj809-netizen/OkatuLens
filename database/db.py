
import sqlite3
import hashlib
import secrets
import hmac
import re

from config import DB_PATH


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():
    """Create and return a database connection."""

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# =========================================================
# PASSWORD SECURITY
# =========================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    )

    return salt, hashed.hex()


def verify_password(password, salt, stored_hash):

    _, entered_hash = hash_password(password, salt)

    return hmac.compare_digest(
        entered_hash,
        stored_hash
    )


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def initialize_database():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # -------------------------------------------------
        # ANIME TABLE
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anime (
                mal_id INTEGER PRIMARY KEY,
                title TEXT,
                synopsis TEXT,
                image_url TEXT,
                score REAL,
                genres TEXT,
                anime_type TEXT,
                episodes INTEGER
            )
        """)

        # -------------------------------------------------
        # LOCAL SAVED COLLECTION
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved (
                mal_id INTEGER,
                collection TEXT,
                PRIMARY KEY (mal_id, collection)
            )
        """)

        # -------------------------------------------------
        # USER ACCOUNTS
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL COLLATE NOCASE,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # -------------------------------------------------
        # USER ANIME TRACKING
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_anime (
                user_id INTEGER NOT NULL,
                mal_id INTEGER NOT NULL,
                status TEXT DEFAULT 'Plan to Watch',
                rating REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                PRIMARY KEY (user_id, mal_id),

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE,

                FOREIGN KEY (mal_id)
                    REFERENCES anime(mal_id)
                    ON DELETE CASCADE,

                CHECK (
                    status IN (
                        'Watching',
                        'Completed',
                        'Plan to Watch',
                        'On Hold',
                        'Dropped'
                    )
                ),

                CHECK (
                    rating IS NULL OR
                    (rating >= 1 AND rating <= 10)
                )
            )
        """)

        # -------------------------------------------------
        # USER PREFERENCES
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INTEGER PRIMARY KEY,
                theme TEXT DEFAULT 'dark',

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)

        # -------------------------------------------------
        # LOCAL PROFILE
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS local_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT DEFAULT '',
                age INTEGER,
                genres TEXT DEFAULT ''
            )
        """)

        # Ensure that a local profile always exists.
        cursor.execute("""
            INSERT OR IGNORE INTO local_profile (
                id, name, age, genres
            )
            VALUES (1, '', NULL, '')
        """)

        conn.commit()

        print("Database initialized successfully!")

    except sqlite3.Error as error:

        conn.rollback()
        print("Database initialization error:", error)
        raise

    finally:
        conn.close()


# =========================================================
# LOCAL PROFILE FUNCTIONS
# =========================================================

def get_local_profile():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name, age, genres
            FROM local_profile
            WHERE id = 1
        """)

        profile = cursor.fetchone()

        # Create the default profile if necessary.
        if profile is None:

            cursor.execute("""
                INSERT OR IGNORE INTO local_profile (
                    id, name, age, genres
                )
                VALUES (1, '', NULL, '')
            """)

            conn.commit()

            return {
                "name": "",
                "age": None,
                "genres": []
            }

        return {
            "name": profile[0] or "",
            "age": profile[1],
            "genres": (
                profile[2].split(",")
                if profile[2]
                else []
            )
        }

    finally:
        conn.close()


def save_local_profile(name, age, genres):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO local_profile (
                id, name, age, genres
            )
            VALUES (1, ?, ?, ?)

            ON CONFLICT(id)
            DO UPDATE SET
                name = excluded.name,
                age = excluded.age,
                genres = excluded.genres
        """, (
            name.strip(),
            age,
            ",".join(genres)
        ))

        conn.commit()

        return True

    except sqlite3.Error as error:

        conn.rollback()
        print("Profile save error:", error)

        return False

    finally:
        conn.close()


# =========================================================
# ANIME DATABASE FUNCTIONS
# =========================================================

def save_anime(anime_list):

    if not anime_list:
        return

    conn = get_connection()

    try:
        cursor = conn.cursor()

        for anime in anime_list:

            cursor.execute("""
                INSERT INTO anime (
                    mal_id,
                    title,
                    synopsis,
                    image_url,
                    score,
                    genres,
                    anime_type,
                    episodes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(mal_id)
                DO UPDATE SET
                    title = excluded.title,
                    synopsis = excluded.synopsis,
                    image_url = excluded.image_url,
                    score = excluded.score,
                    genres = excluded.genres,
                    anime_type = excluded.anime_type,
                    episodes = excluded.episodes
            """, (
                anime["mal_id"],
                anime.get("title", "Unknown"),
                anime.get("synopsis", ""),
                anime.get("image_url", ""),
                anime.get("score"),
                anime.get("genres", ""),
                anime.get("anime_type", "Unknown"),
                anime.get("episodes")
            ))

        conn.commit()

        print("Anime saved to local database!")

    except sqlite3.Error as error:

        conn.rollback()
        print("Anime database save error:", error)

    finally:
        conn.close()


def get_all_anime():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM anime
            ORDER BY score DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()


# =========================================================
# ACCOUNT FUNCTIONS (OPTIONAL LOGIN)
# =========================================================

def register_user(email, username, password):

    email = email.strip().lower()
    username = username.strip()

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return False, "Enter a valid email address."

    if not username:
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt, password_hash = hash_password(password)

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (
                email,
                username,
                password_hash,
                password_salt
            )
            VALUES (?, ?, ?, ?)
        """, (
            email,
            username,
            password_hash,
            salt
        ))

        user_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO user_preferences (user_id)
            VALUES (?)
        """, (user_id,))

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        conn.rollback()
        return False, "This email is already registered."

    finally:
        conn.close()


def login_user(email, password):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                user_id,
                email,
                username,
                password_hash,
                password_salt
            FROM users
            WHERE email = ? COLLATE NOCASE
        """, (email.strip(),))

        user = cursor.fetchone()

        if user is None:
            return None

        user_id, email, username, stored_hash, salt = user

        if verify_password(password, salt, stored_hash):

            return {
                "user_id": user_id,
                "email": email,
                "username": username
            }

        return None

    finally:
        conn.close()


# =========================================================
# USER ANIME TRACKING
# =========================================================

def update_user_anime(
    user_id,
    mal_id,
    status=None,
    rating=None
):

    valid_statuses = (
        "Watching",
        "Completed",
        "Plan to Watch",
        "On Hold",
        "Dropped"
    )

    if status is not None and status not in valid_statuses:
        return False

    if rating is not None:

        try:
            rating = float(rating)

        except (ValueError, TypeError):
            return False

        if not 1 <= rating <= 10:
            return False

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT status, rating
            FROM user_anime
            WHERE user_id = ? AND mal_id = ?
        """, (user_id, mal_id))

        existing = cursor.fetchone()

        if existing:

            final_status = (
                status if status is not None else existing[0]
            )

            final_rating = (
                rating if rating is not None else existing[1]
            )

        else:

            final_status = (
                status if status is not None
                else "Plan to Watch"
            )

            final_rating = rating

        cursor.execute("""
            INSERT INTO user_anime (
                user_id,
                mal_id,
                status,
                rating
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(user_id, mal_id)
            DO UPDATE SET
                status = excluded.status,
                rating = excluded.rating,
                updated_at = CURRENT_TIMESTAMP
        """, (
            user_id,
            mal_id,
            final_status,
            final_rating
        ))

        conn.commit()

        return True

    except sqlite3.Error as error:

        conn.rollback()
        print("Anime tracking error:", error)

        return False

    finally:
        conn.close()


def get_user_anime(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                anime.*,
                user_anime.status,
                user_anime.rating

            FROM user_anime

            JOIN anime
                ON anime.mal_id = user_anime.mal_id

            WHERE user_anime.user_id = ?

            ORDER BY user_anime.updated_at DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:
        conn.close()


# =========================================================
# PROFILE STATISTICS
# =========================================================

def get_user_stats(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),

                SUM(
                    CASE WHEN status = 'Completed'
                    THEN 1 ELSE 0 END
                ),

                SUM(
                    CASE WHEN status = 'Watching'
                    THEN 1 ELSE 0 END
                ),

                SUM(
                    CASE WHEN status = 'Plan to Watch'
                    THEN 1 ELSE 0 END
                ),

                AVG(rating)

            FROM user_anime

            WHERE user_id = ?
        """, (user_id,))

        row = cursor.fetchone()

        cursor.execute("""
            SELECT COALESCE(SUM(anime.episodes), 0)

            FROM user_anime

            JOIN anime
                ON anime.mal_id = user_anime.mal_id

            WHERE user_anime.user_id = ?
            AND user_anime.status = 'Completed'
        """)

        episodes = cursor.fetchone()[0]

        return {
            "total_tracked": row[0] or 0,
            "completed": row[1] or 0,
            "watching": row[2] or 0,
            "plan_to_watch": row[3] or 0,

            "average_rating": (
                round(row[4], 2)
                if row[4] is not None
                else 0
            ),

            "episodes_completed": episodes or 0
        }

    finally:
        conn.close()


# =========================================================
# THEME PREFERENCES
# =========================================================

def get_user_theme(user_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT theme
            FROM user_preferences
            WHERE user_id = ?
        """, (user_id,))

        result = cursor.fetchone()

        return result[0] if result else "dark"

    finally:
        conn.close()


def update_user_theme(user_id, theme):

    if theme not in ("dark", "light", "system"):
        return False

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO user_preferences (
                user_id,
                theme
            )
            VALUES (?, ?)

            ON CONFLICT(user_id)
            DO UPDATE SET
                theme = excluded.theme
        """, (user_id, theme))

        conn.commit()

        return True

    except sqlite3.Error as error:

        conn.rollback()
        print("Theme update error:", error)

        return False

    finally:
        conn.close()

def add_to_collection(anime, collection):
    """Save an anime to Favourites or Watchlist."""
    if collection not in ("Favourites", "Watchlist"):
        return False

    try:
        save_anime([anime])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR IGNORE INTO saved (mal_id, collection)
            VALUES (?, ?)
            """,
            (anime["mal_id"], collection)
        )

        conn.commit()
        conn.close()
        return True

    except Exception as error:
        print("Add to collection error:", error)
        return False


def get_collection(collection):
    """Retrieve all anime saved in a collection."""
    if collection not in ("Favourites", "Watchlist"):
        return []

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT anime.mal_id, anime.title, anime.synopsis,
                   anime.image_url, anime.score, anime.genres,
                   anime.anime_type, anime.episodes
            FROM anime
            INNER JOIN saved ON anime.mal_id = saved.mal_id
            WHERE saved.collection = ?
            ORDER BY anime.title
            """,
            (collection,)
        )

        rows = cursor.fetchall()
        conn.close()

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
        print("Get collection error:", error)
        return []


def remove_from_collection(mal_id, collection):
    """Remove an anime from a collection."""
    if collection not in ("Favourites", "Watchlist"):
        return False

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM saved
            WHERE mal_id = ? AND collection = ?
            """,
            (mal_id, collection)
        )

        conn.commit()
        conn.close()
        return True

    except Exception as error:
        print("Remove from collection error:", error)
        return False
