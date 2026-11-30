
import customtkinter as ctk
from PIL import Image
import threading
import sqlite3

from config import *
from database.db import initialize_database, get_all_anime, get_connection
from image import get_poster
from engine.recommender import AnimeRecommender


ctk.set_appearance_mode("dark")


class OkatuLens(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1280x800")
        self.minsize(1050, 680)
        self.configure(fg_color=BG)

        initialize_database()

        self.anime_data = []
        self.current_results = []
        self.display_count = 0
        self.page_size = 12
        self.poster_references = []
        self.image_jobs = set()

        self.load_database()

        print("Training recommendation engine...")
        self.recommender = AnimeRecommender(self.anime_data)

        self.create_layout()
        self.navigate("Home")

    # DATABASE

    def load_database(self):

        rows = get_all_anime()

        self.anime_data = [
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

        print("Anime loaded:", len(self.anime_data))

    # MAIN LAYOUT

    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()

    # SIDEBAR

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=225,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦ OKATULENS",
            font=("Georgia", 25, "bold"),
            text_color=WHITE
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="YOUR ANIME UNIVERSE",
            font=(FONT_MAIN, 9, "bold"),
            text_color=PURPLE
        ).pack(pady=(0, 35))

        self.nav_buttons = {}

        pages = [
            ("⌂", "Home"),
            ("◈", "Discover"),
            ("✧", "For You"),
            ("♡", "Favourites"),
            ("▣", "Watchlist"),
            ("♙", "Profile"),
            ("⚙", "Settings")
        ]

        for icon, page in pages:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {icon}    {page}",
                font=(FONT_MAIN, 14),
                anchor="w",
                height=45,
                corner_radius=12,
                fg_color="transparent",
                hover_color=CARD_HOVER,
                text_color=WHITE,
                command=lambda p=page: (
    print("BUTTON CLICKED:", p),
    self.navigate(p)
)
            )

            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[page] = button

        ctk.CTkLabel(
            self.sidebar,
            text="FIND YOUR NEXT\nFAVOURITE STORY.",
            font=("Georgia", 16, "bold"),
            text_color=MUTED,
            justify="left"
        ).pack(side="bottom", anchor="w", padx=23, pady=30)

    # MAIN AREA

    def create_main_area(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=25,
            pady=20
        )

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Discover your next obsession.",
            font=("Georgia", 23, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w")

        self.search_var = ctk.StringVar()

        self.search_entry = ctk.CTkEntry(
            header,
            width=250,
            height=40,
            textvariable=self.search_var,
            placeholder_text="Search anime...",
            fg_color=CARD,
            border_color=CARD_HOVER,
            corner_radius=12
        )

        self.search_entry.grid(row=0, column=1, padx=10)
        self.search_entry.bind("<Return>", self.search_anime)

        self.content = ctk.CTkScrollableFrame(
            self.main,
            fg_color=BG,
            corner_radius=0
        )

        self.content.grid(row=1, column=0, sticky="nsew")

    # NAVIGATION

    def navigate(self, page):

        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color=CARD_HOVER if name == page else "transparent"
            )

        if page == "Home":
            self.show_home()

        elif page == "Discover":
            self.show_discover()
        elif page == "For You":
            self.show_for_you()

        elif page == "Favourites":
            self.show_collection("Favourites")

        elif page == "Watchlist":
            self.show_collection("Watchlist")
        elif page == "Profile":
            self.show_profile()

        elif page == "Settings":
            self.show_settings()

        else:
            self.show_placeholder(page)

    def show_profile(self):
        self.clear_content()

        title = ctk.CTkLabel(
            self.content,
            text="MY PROFILE",
            font=("Arial", 28, "bold"),
            text_color="#A78BFA"
        )
        title.pack(pady=30)

        subtitle = ctk.CTkLabel(
            self.content,
            text="Your personal anime space",
            font=("Arial", 15),
            text_color="#AAAAAA"
        )
        subtitle.pack(pady=10)

        profile = ctk.CTkFrame(self.content, corner_radius=15)
        profile.pack(padx=40, pady=20, fill="x")

        ctk.CTkLabel(
            profile,
            text="Welcome to OkatuLens!",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        ctk.CTkLabel(
        profile,
        text="Anime enthusiast | Your recommendations, your world",
        font=("Arial", 13)
    ).pack(pady=10)


    def show_settings(self):
            self.clear_content()

            title = ctk.CTkLabel(
                self.content,
                text="SETTINGS",
                font=("Arial", 28, "bold"),
                text_color="#A78BFA"
            )
            title.pack(pady=30)

            ctk.CTkLabel(
                self.content,
                text="Customize your OkatuLens experience",
                font=("Arial", 15)
            ).pack(pady=15)

            ctk.CTkLabel(
                self.content,
                text="Appearance Mode",
                font=("Arial", 17, "bold")
            ).pack(pady=15)

            appearance = ctk.CTkOptionMenu(
                self.content,
                values=["Dark", "Light", "System"],
                command=lambda mode: ctk.set_appearance_mode(mode.lower())
            )
            appearance.set("Dark")
            appearance.pack(pady=10)

    # COMMON FUNCTIONS

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.poster_references.clear()

    def heading(self, title, subtitle):

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Georgia", 27, "bold"),
            text_color=WHITE
        ).pack(anchor="w", pady=(10, 3))

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            font=(FONT_MAIN, 12),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 12))

    # HOME PAGE

    def show_home(self):

        self.clear_content()

        self.heading(
            "Welcome to OkatuLens",
            "A universe full of stories waiting to be discovered."
        )

        hero = ctk.CTkFrame(
            self.content,
            height=220,
            corner_radius=22,
            fg_color="#251A38"
        )

        hero.pack(fill="x", pady=15)
        hero.pack_propagate(False)

        ctk.CTkLabel(
            hero,
            text="ENTER A WORLD\nBEYOND IMAGINATION.",
            font=("Georgia", 31, "bold"),
            text_color=WHITE,
            justify="left"
        ).pack(anchor="w", padx=30, pady=(30, 8))

        ctk.CTkLabel(
            hero,
            text="Discover stories that match your personality.",
            font=(FONT_MAIN, 13),
            text_color="#D0BFEA"
        ).pack(anchor="w", padx=32)

        ctk.CTkButton(
            hero,
            text="Explore Anime  →",
            width=165,
            height=40,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=lambda: self.navigate("Discover")
        ).pack(anchor="w", padx=30, pady=16)

        ctk.CTkLabel(
            self.content,
            text=f"YOUR ANIME UNIVERSE  ·  {len(self.anime_data):,} TITLES",
            font=(FONT_MAIN, 17, "bold"),
            text_color=WHITE
        ).pack(anchor="w", pady=(25, 12))

        popular = sorted(
            self.anime_data,
            key=lambda x: x["score"] or 0,
            reverse=True
        )[:8]

        self.create_anime_grid(popular)

    # DISCOVER PAGE

    def show_discover(self):

        self.clear_content()

        self.heading(
            "Explore Anime",
            f"Browse your collection of {len(self.anime_data):,} anime titles."
        )

        controls = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        controls.pack(fill="x", pady=12)

        self.genre_var = ctk.StringVar(value="All Genres")

        genres = {"All Genres"}

        for anime in self.anime_data:
            for genre in anime["genres"].split(","):
                genre = genre.strip()
                if genre:
                    genres.add(genre)

        self.genre_menu = ctk.CTkOptionMenu(
            controls,
            values=sorted(genres),
            variable=self.genre_var,
            fg_color=CARD,
            button_color=PURPLE,
            button_hover_color="#8058E8",
            command=lambda _: self.apply_filters()
        )

        self.genre_menu.pack(side="left", padx=(0, 12))

        self.sort_var = ctk.StringVar(value="Top Rated")

        self.sort_menu = ctk.CTkOptionMenu(
            controls,
            values=["Top Rated", "A-Z"],
            variable=self.sort_var,
            fg_color=CARD,
            button_color=PURPLE,
            button_hover_color="#8058E8",
            command=lambda _: self.apply_filters()
        )

        self.sort_menu.pack(side="left")

        self.results_label = ctk.CTkLabel(
            self.content,
            text="",
            font=(FONT_MAIN, 11),
            text_color=MUTED
        )

        self.results_label.pack(anchor="w", pady=10)

        self.results_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.results_frame.pack(fill="x")

        self.apply_filters()

    def search_anime(self, event=None):

        self.navigate("Discover")
        self.apply_filters()

    def apply_filters(self):

        query = self.search_var.get().strip().lower()
        genre = self.genre_var.get()

        results = [
            anime for anime in self.anime_data
            if query in anime["title"].lower()
            and (
                genre == "All Genres"
                or genre.lower() in anime["genres"].lower()
            )
        ]

        if self.sort_var.get() == "Top Rated":
            results.sort(
                key=lambda x: x["score"] or 0,
                reverse=True
            )
        else:
            results.sort(key=lambda x: x["title"].lower())

        self.current_results = results
        self.display_count = 0

        self.render_discover_results()

    def render_discover_results(self):

        for widget in self.results_frame.winfo_children():
            widget.destroy()

        self.poster_references.clear()

        self.results_label.configure(
            text=f"{len(self.current_results):,} anime found"
        )

        self.display_count = min(
            self.page_size,
            len(self.current_results)
        )

        self.create_anime_grid(
            self.current_results[:self.display_count],
            parent=self.results_frame
        )

        if self.display_count < len(self.current_results):

            ctk.CTkButton(
                self.results_frame,
                text="Load More Anime  ↓",
                fg_color=CARD,
                hover_color=CARD_HOVER,
                text_color=WHITE,
                command=self.load_more
            ).pack(pady=20)

    def load_more(self):

        old_count = self.display_count

        self.display_count = min(
            old_count + self.page_size,
            len(self.current_results)
        )

        # Rebuild the grid with the expanded result list.
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        self.poster_references.clear()

        self.create_anime_grid(
            self.current_results[:self.display_count],
            parent=self.results_frame
        )

        if self.display_count < len(self.current_results):

            ctk.CTkButton(
                self.results_frame,
                text="Load More Anime  ↓",
                fg_color=CARD,
                hover_color=CARD_HOVER,
                text_color=WHITE,
                command=self.load_more
            ).pack(pady=20)

    # ANIME CARDS

    def create_anime_grid(self, anime_list, parent=None):

        parent = parent or self.content

        grid = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        grid.pack(fill="x", pady=10)

        for index, anime in enumerate(anime_list):

            row = index // 4
            column = index % 4

            card = ctk.CTkFrame(
                grid,
                width=175,
                height=300,
                corner_radius=15,
                fg_color=CARD,
                border_width=1,
                border_color=CARD_HOVER
            )

            card.grid(
                row=row,
                column=column,
                padx=7,
                pady=9,
                sticky="n"
            )

            card.grid_propagate(False)

            poster_label = ctk.CTkLabel(
                card,
                text="✦\n\nLoading poster...",
                font=(FONT_MAIN, 12),
                text_color=MUTED,
                fg_color="#21192D",
                corner_radius=10,
                width=145,
                height=195
            )

            poster_label.pack(pady=(10, 7))

            title = anime["title"]

            ctk.CTkLabel(
                card,
                text=title[:24] + ("..." if len(title) > 24 else ""),
                font=(FONT_MAIN, 12, "bold"),
                text_color=WHITE,
                wraplength=150
            ).pack(anchor="w", padx=10)

            score = anime["score"]

            score_text = (
                f"★ {score:.1f}"
                if score is not None else "★ Not rated"
            )

            ctk.CTkLabel(
                card,
                text=score_text,
                font=(FONT_MAIN, 10),
                text_color=PURPLE
            ).pack(anchor="w", padx=10, pady=3)

            card.bind(
                "<Button-1>",
                lambda event, item=anime: self.show_details(item)
            )

            self.load_poster_async(anime, poster_label)

    # POSTER LOADING

    def load_poster_async(self, anime, label):

        mal_id = anime["mal_id"]

        if not anime["image_url"] or mal_id in self.image_jobs:
            return

        self.image_jobs.add(mal_id)

        def worker():

            try:
                poster = get_poster(
                    mal_id,
                    anime["image_url"]
                )

                if poster:
                    poster = poster.convert("RGB")

                self.after(
                    0,
                    lambda: self.display_poster(
                        poster,
                        label,
                        mal_id
                    )
                )

            except Exception as error:
                print("Poster error:", error)

            finally:
                self.image_jobs.discard(mal_id)

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def display_poster(self, poster, label, mal_id):

        if not self.winfo_exists():
            return

        if not label.winfo_exists():
            return

        if poster is None:
            label.configure(text="Poster unavailable")
            return

        poster_image = ctk.CTkImage(
            light_image=poster,
            dark_image=poster,
            size=(145, 195)
    )

        label.configure(
        image=poster_image,
        text=""
    )

        # Keep a reference on the label itself
        label.image = poster_image

        self.poster_references.append(poster_image)
    # ANIME DETAILS

    def show_details(self, anime):

        window = ctk.CTkToplevel(self)
        window.title(anime["title"])
        window.geometry("650x570")
        window.configure(fg_color=BG)
        window.transient(self)

        ctk.CTkLabel(
            window,
            text=anime["title"],
            font=("Georgia", 24, "bold"),
            text_color=WHITE,
            wraplength=570
        ).pack(pady=(25, 12))

        score = anime["score"]
        score_text = f"{score:.1f}" if score is not None else "Not rated"

        info = (
            f"★ {score_text}     "
            f"Type: {anime['anime_type']}     "
            f"Episodes: {anime['episodes'] or 'Unknown'}"
        )

        ctk.CTkLabel(
            window,
            text=info,
            font=(FONT_MAIN, 12),
            text_color=PURPLE
        ).pack(pady=8)

        ctk.CTkLabel(
            window,
            text=f"Genres: {anime['genres'] or 'Unknown'}",
            font=(FONT_MAIN, 12),
            text_color=MUTED,
            wraplength=570
        ).pack(pady=8)

        synopsis = ctk.CTkTextbox(
            window,
            width=560,
            height=230,
            fg_color=CARD,
            text_color=WHITE,
            corner_radius=12
        )

        synopsis.pack(padx=25, pady=15)
        synopsis.insert("1.0", anime["synopsis"] or "Synopsis unavailable.")
        synopsis.configure(state="disabled")

        buttons = ctk.CTkFrame(
            window,
            fg_color="transparent"
        )

        buttons.pack(pady=10)

        ctk.CTkButton(
            window,
            text="✦ Find Similar Anime",
            width=200,
            height=40,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=lambda: (
                window.destroy(),
                self.show_similar(anime)
            )
        ).pack(pady=8)

        ctk.CTkButton(
            buttons,
            text="♡ Favourite",
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=lambda: self.save_anime(anime, "Favourites")
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="＋ Watchlist",
            fg_color=CARD_HOVER,
            hover_color="#38294A",
            text_color=WHITE,
            command=lambda: self.save_anime(anime, "Watchlist")
        ).pack(side="left", padx=8)

    # SAVE COLLECTIONS

    def save_anime(self, anime, collection):

        conn = get_connection()

        conn.execute(
            """
            INSERT OR IGNORE INTO saved (mal_id, collection)
            VALUES (?, ?)
            """,
            (anime["mal_id"], collection)
        )

        conn.commit()
        conn.close()

        print(anime["title"], "saved to", collection)

    def show_collection(self, collection):

        self.clear_content()

        self.heading(
            collection,
            "Your personal anime collection."
        )

        conn = get_connection()

        rows = conn.execute(
            """
            SELECT mal_id
            FROM saved
            WHERE collection = ?
            """,
            (collection,)
        ).fetchall()

        conn.close()

        saved_ids = {row[0] for row in rows}

        saved_anime = [
            anime for anime in self.anime_data
            if anime["mal_id"] in saved_ids
        ]

        if not saved_anime:
            ctk.CTkLabel(
                self.content,
                text="Nothing here yet. Discover some anime!",
                font=(FONT_MAIN, 14),
                text_color=MUTED
            ).pack(pady=40)

            return

        self.create_anime_grid(saved_anime)
    # FOR YOU - ML RECOMMENDATIONS

def show_for_you(self):

    self.clear_content()

    self.heading(
        "Made For You ✦",
        "Choose an anime and discover stories with similar themes."
    )

    search_frame = ctk.CTkFrame(
        self.content,
        fg_color=CARD,
        corner_radius=15
    )

    search_frame.pack(fill="x", pady=20, padx=5)

    ctk.CTkLabel(
        search_frame,
        text="Which anime do you like?",
        font=(FONT_MAIN, 16, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=20, pady=(18, 8))

    self.recommendation_var = ctk.StringVar()

    entry = ctk.CTkEntry(
        search_frame,
        textvariable=self.recommendation_var,
        placeholder_text="Example: Death Note",
        width=350,
        height=42,
        fg_color=BG,
        border_color=CARD_HOVER
    )

    entry.pack(anchor="w", padx=20, pady=8)
    entry.bind("<Return>", lambda event: self.search_for_you())

    ctk.CTkButton(
        search_frame,
        text="Find My Recommendations  ✦",
        fg_color=PURPLE,
        hover_color="#8058E8",
        text_color="#171020",
        command=self.search_for_you
    ).pack(anchor="w", padx=20, pady=(5, 18))


def search_for_you(self):

    query = self.recommendation_var.get().strip().lower()

    if not query:
        return

    matches = [
        anime for anime in self.anime_data
        if anime["title"].lower() == query
    ]

    if not matches:
        matches = [
            anime for anime in self.anime_data
            if query in anime["title"].lower()
        ]

    if not matches:
        self.heading(
            "No anime found",
            "Try another anime title."
        )
        return

    self.show_similar(matches[0])


def show_similar(self, anime):

    self.clear_content()

    self.heading(
        "Because You Watched ✦",
        f"Anime similar to {anime['title']}"
    )

    recommendations = self.recommender.recommend(
        anime["title"],
        limit=12
    )

    if not recommendations:
        ctk.CTkLabel(
            self.content,
            text="No recommendations found for this anime.",
            text_color=MUTED
        ).pack(pady=30)

        return

    self.create_anime_grid(recommendations)
    # OTHER PAGES

    
def show_placeholder(self, page):

    self.clear_content()

    if page != "Profile":
        self.heading(
            page,
            f"Your {page.lower()} space is coming soon."
        )
        return

    self.heading(
        "My Profile ✦",
        "Your personal anime universe."
    )

    conn = get_connection()

    favourite_count = conn.execute(
        "SELECT COUNT(*) FROM saved WHERE collection = ?",
        ("Favourites",)
    ).fetchone()[0]

    watchlist_count = conn.execute(
        "SELECT COUNT(*) FROM saved WHERE collection = ?",
        ("Watchlist",)
    ).fetchone()[0]

    conn.close()

    profile = ctk.CTkFrame(
        self.content,
        fg_color=CARD,
        corner_radius=20
    )
    profile.pack(fill="x", pady=20)

    ctk.CTkLabel(
        profile,
        text="✦",
        font=("Georgia", 55, "bold"),
        text_color=PURPLE
    ).pack(pady=(25, 5))

    ctk.CTkLabel(
        profile,
        text="Anime Explorer",
        font=("Georgia", 25, "bold"),
        text_color=WHITE
    ).pack()

    ctk.CTkLabel(
        profile,
        text="Welcome to your personal anime space.",
        font=(FONT_MAIN, 13),
        text_color=MUTED
    ).pack(pady=(5, 25))

    stats = ctk.CTkFrame(
        self.content,
        fg_color="transparent"
    )
    stats.pack(fill="x", pady=15)

    stat_items = [
        ("ANIME LIBRARY", len(self.anime_data)),
        ("FAVOURITES", favourite_count),
        ("WATCHLIST", watchlist_count)
    ]

    for index, (label, value) in enumerate(stat_items):

        card = ctk.CTkFrame(
            stats,
            fg_color=CARD,
            corner_radius=15
        )

        card.grid(
            row=0,
            column=index,
            padx=7,
            pady=5,
            sticky="ew"
        )

        stats.grid_columnconfigure(index, weight=1)

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Georgia", 28, "bold"),
            text_color=PURPLE
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            card,
            text=label,
            font=(FONT_MAIN, 10, "bold"),
            text_color=MUTED
        ).pack(pady=(0, 20))

    ctk.CTkLabel(
        self.content,
        text="YOUR ANIME JOURNEY",
        font=(FONT_MAIN, 17, "bold"),
        text_color=WHITE
    ).pack(anchor="w", pady=(25, 10))

    ctk.CTkLabel(
        self.content,
        text="Explore new worlds. Discover new stories. Build your collection.",
        font=(FONT_MAIN, 12),
        text_color=MUTED,
        wraplength=650
    ).pack(anchor="w", pady=5)


if __name__ == "__main__":

    app = OkatuLens()
    app.mainloop()
