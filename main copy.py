
import customtkinter as ctk
import threading

from config import *

from database.db import (
    initialize_database,
    save_anime,
    register_user,
    login_user,
    get_user_stats,
    get_user_theme,
    update_user_theme,
    get_local_profile,
    save_local_profile,
    add_to_collection,
    get_collection,
    remove_from_collection
)

from anime_api import fetch_top_anime, search_anime
from image import get_poster


class OkatuLens(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry("1280x800")
        self.minsize(1050, 680)

        initialize_database()

        self.anime_data = []
        self.current_user = None
        self.anime_loading = False
        self.poster_refs = []
        self.search_token = 0

        ctk.set_appearance_mode("dark")
        self.configure(fg_color=BG)

        self.create_layout()
        self.navigate("Home")

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()

    # =====================================================
    # SIDEBAR
    # =====================================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦ OKATULENS",
            font=("Georgia", 25, "bold"),
            text_color=WHITE
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="ANIME DISCOVERY UNIVERSE",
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
                command=lambda p=page: self.navigate(p)
            )

            button.pack(
                fill="x",
                padx=14,
                pady=4
            )

            self.nav_buttons[page] = button

        ctk.CTkLabel(
            self.sidebar,
            text="FIND YOUR NEXT\nFAVOURITE STORY.",
            font=("Georgia", 17, "bold"),
            text_color=MUTED,
            justify="left"
        ).pack(
            side="bottom",
            anchor="w",
            padx=23,
            pady=30
        )

    # =====================================================
    # MAIN AREA
    # =====================================================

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

        # HEADER

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Discover your next obsession.",
            font=("Georgia", 23, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.search_var = ctk.StringVar()

        self.search_entry = ctk.CTkEntry(
            header,
            width=230,
            height=40,
            textvariable=self.search_var,
            placeholder_text="Search anime...",
            fg_color=CARD,
            border_color=CARD_HOVER,
            corner_radius=12
        )

        self.search_entry.grid(
            row=0,
            column=1,
            padx=10
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.perform_search()
        )

        ctk.CTkButton(
            header,
            text="Search",
            width=75,
            height=40,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=self.perform_search
        ).grid(
            row=0,
            column=2
        )

        # CONTENT

        self.content = ctk.CTkScrollableFrame(
            self.main,
            fg_color=BG,
            corner_radius=0
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

    # =====================================================
    # NAVIGATION
    # =====================================================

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

        elif page == "Profile":
            self.show_profile()

        elif page == "Settings":
            self.show_settings()
        elif page == "Favourites":
            self.show_collection("Favourites")

        elif page == "Watchlist":
            self.show_collection("Watchlist")

    # =====================================================
    # COMMON METHODS
    # =====================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        self.poster_refs.clear()

    def heading(self, title, subtitle):

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Georgia", 25, "bold"),
            text_color=WHITE
        ).pack(
            anchor="w",
            pady=(10, 3)
        )

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            font=(FONT_MAIN, 12),
            text_color=MUTED
        ).pack(anchor="w")

    
    def show_placeholder(self, page, message):

        self.clear_content()

        self.heading(
            page,
            message
        )

    # =====================================================
    # FAVOURITES AND WATCHLIST
    # =====================================================

    def show_collection(self, collection):

        self.clear_content()

        if collection == "Favourites":
            subtitle = "The anime stories you love the most."
            empty_message = "Your favourites collection is empty."
        else:
            subtitle = "Anime you plan to watch next."
            empty_message = "Your watchlist is empty."

        self.heading(collection, subtitle)

        anime_list = get_collection(collection)

        if not anime_list:

            empty_card = ctk.CTkFrame(
                self.content,
                fg_color=CARD,
                corner_radius=18
            )

            empty_card.pack(fill="x", pady=25)

            ctk.CTkLabel(
                empty_card,
                text="✧",
                font=("Georgia", 45),
                text_color=PURPLE
            ).pack(pady=(25, 5))

            ctk.CTkLabel(
                empty_card,
                text=empty_message,
                font=("Georgia", 19, "bold"),
                text_color=WHITE
            ).pack(pady=5)

            ctk.CTkLabel(
                empty_card,
                text="Explore anime and save something you love.",
                font=(FONT_MAIN, 12),
                text_color=MUTED
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                empty_card,
                text="Explore Anime →",
                fg_color=PURPLE,
                hover_color="#8058E8",
                text_color="#171020",
                command=lambda: self.navigate("Discover")
            ).pack(pady=(0, 25))

            return

        ctk.CTkLabel(
            self.content,
            text=f"{len(anime_list)} anime saved",
            font=(FONT_MAIN, 12),
            text_color=PURPLE
        ).pack(anchor="w", pady=(15, 5))

        grid = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        grid.pack(fill="x", pady=10)

        self.display_anime_cards(
            anime_list,
            grid,
            collection=collection
        )

    def save_anime_to_collection(self, anime, collection):

        success = add_to_collection(anime, collection)

        if success:
            print(f"{anime.get('title')} added to {collection}!")
        else:
            print("Unable to save anime.")

    def delete_saved_anime(self, anime, collection):

        success = remove_from_collection(
            anime["mal_id"],
            collection
        )

        if success:
            self.show_collection(collection)
        else:
            print("Unable to remove anime.")

    # =====================================================
    # HOME PAGE
    # =====================================================

    def show_home(self):

        self.clear_content()

        self.heading(
            "Welcome to OkatuLens",
            "A universe full of stories waiting to be discovered."
        )

        # HERO SECTION

        hero = ctk.CTkFrame(
            self.content,
            height=230,
            corner_radius=22,
            fg_color="#251A38"
        )

        hero.pack(
            fill="x",
            pady=15
        )

        hero.pack_propagate(False)

        ctk.CTkLabel(
            hero,
            text="ENTER A WORLD\nBEYOND IMAGINATION.",
            font=("Georgia", 32, "bold"),
            text_color=WHITE,
            justify="left"
        ).pack(
            anchor="w",
            padx=30,
            pady=(35, 10)
        )

        ctk.CTkLabel(
            hero,
            text="Explore anime that matches your taste.",
            font=(FONT_MAIN, 13),
            text_color="#D0BFEA"
        ).pack(
            anchor="w",
            padx=32
        )

        ctk.CTkButton(
            hero,
            text="Explore Anime  →",
            width=160,
            height=38,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=lambda: self.navigate("Discover")
        ).pack(
            anchor="w",
            padx=30,
            pady=18
        )

        # ANIME SECTION

        self.heading(
            "Your Anime Universe",
            "Explore popular anime and find your next favourite."
        )

        self.home_status = ctk.CTkLabel(
            self.content,
            text="Loading your anime universe...",
            font=(FONT_MAIN, 13),
            text_color=MUTED
        )

        self.home_status.pack(
            anchor="w",
            pady=15
        )

        self.anime_grid = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.anime_grid.pack(
            fill="x",
            pady=10
        )

        if self.anime_data:

            self.home_status.configure(
                text=f"Showing {min(12, len(self.anime_data))} anime"
            )

            self.display_anime_cards(
                self.anime_data[:12],
                self.anime_grid
            )

        else:
            self.load_home_anime()

    # =====================================================
    # LOAD HOME ANIME
    # =====================================================

    def load_home_anime(self):

        if self.anime_loading:
            return

        self.anime_loading = True

        self.home_status.configure(
            text="Discovering amazing anime..."
        )

        def worker():

            try:
                anime_list = fetch_top_anime(pages=2)

                self.after(
                    0,
                    lambda: self.finish_home_loading(anime_list)
                )

            except Exception as error:

                print("Anime loading error:", error)

                self.after(
                    0,
                    lambda: self.finish_home_loading([])
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def finish_home_loading(self, anime_list):

        self.anime_loading = False

        if not self.winfo_exists():
            return

        self.anime_data = anime_list

        if not hasattr(self, "home_status"):
            return

        if not self.home_status.winfo_exists():
            return

        if not anime_list:

            self.home_status.configure(
                text="Unable to load anime. Please try again later."
            )

            return

        self.home_status.configure(
            text=f"Showing {min(12, len(anime_list))} anime"
        )

        if hasattr(self, "anime_grid") and self.anime_grid.winfo_exists():

            self.display_anime_cards(
                anime_list[:12],
                self.anime_grid
            )

    # =====================================================
    # DISCOVER PAGE
    # =====================================================

    def show_discover(self):

        self.clear_content()

        self.heading(
            "Discover Anime",
            "Explore popular anime from around the world."
        )

        if not self.anime_data:

            status = ctk.CTkLabel(
                self.content,
                text="Loading anime...",
                text_color=MUTED
            )

            status.pack(
                anchor="w",
                pady=15
            )

            def worker():

                try:
                    anime_list = fetch_top_anime(pages=2)

                    self.after(
                        0,
                        lambda: self.finish_discover_loading(
                            anime_list,
                            status
                        )
                    )

                except Exception as error:

                    print("Discover loading error:", error)

                    self.after(
                        0,
                        lambda: status.configure(
                            text="Unable to load anime."
                        ) if status.winfo_exists() else None
                    )

            threading.Thread(
                target=worker,
                daemon=True
            ).start()

        else:

            self.discover_grid = ctk.CTkFrame(
                self.content,
                fg_color="transparent"
            )

            self.discover_grid.pack(
                fill="x",
                pady=15
            )

            self.display_anime_cards(
                self.anime_data[:24],
                self.discover_grid
            )

    def finish_discover_loading(self, anime_list, status):

        if not self.winfo_exists():
            return

        if not status.winfo_exists():
            return

        if not anime_list:

            status.configure(
                text="Unable to load anime."
            )

            return

        self.anime_data = anime_list

        status.destroy()

        self.discover_grid = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.discover_grid.pack(
            fill="x",
            pady=15
        )

        self.display_anime_cards(
            anime_list[:24],
            self.discover_grid
        )

    # =====================================================
    # FOR YOU PAGE
    # =====================================================

    def show_for_you(self):

        self.clear_content()

        self.heading(
            "Made For You",
            "Anime recommendations based on your favourite genres."
        )

        profile = get_local_profile()
        preferred_genres = profile.get("genres", [])

        if not preferred_genres:

            ctk.CTkLabel(
                self.content,
                text="Select your favourite genres in Profile to get recommendations.",
                font=(FONT_MAIN, 14),
                text_color=MUTED,
                wraplength=650
            ).pack(
                anchor="w",
                pady=25
            )

            ctk.CTkButton(
                self.content,
                text="Set Up Your Profile",
                fg_color=PURPLE,
                hover_color="#8058E8",
                text_color="#171020",
                command=lambda: self.navigate("Profile")
            ).pack(anchor="w")

            return

        if not self.anime_data:

            self.heading(
                "Loading recommendations",
                "Please wait while we discover anime for you."
            )

            def worker():

                try:
                    anime_list = fetch_top_anime(pages=2)

                    self.after(
                        0,
                        lambda: self.finish_recommendations(anime_list)
                    )

                except Exception as error:
                    print("Recommendation error:", error)

            threading.Thread(
                target=worker,
                daemon=True
            ).start()

            return

        self.display_recommendations()

    def finish_recommendations(self, anime_list):

        if not self.winfo_exists():
            return

        self.anime_data = anime_list

        self.show_for_you()

    def display_recommendations(self):

        profile = get_local_profile()
        preferred_genres = profile.get("genres", [])

        recommended = []

        for anime in self.anime_data:

            anime_genres = anime.get("genres", "").lower()

            if any(
                genre.lower() in anime_genres
                for genre in preferred_genres
            ):
                recommended.append(anime)

        if not recommended:

            ctk.CTkLabel(
                self.content,
                text="No matching anime found. Try selecting more genres in your Profile.",
                text_color=MUTED,
                wraplength=650
            ).pack(
                anchor="w",
                pady=20
            )

            return

        ctk.CTkLabel(
            self.content,
            text=f"Found {len(recommended)} recommendations for you.",
            font=(FONT_MAIN, 13),
            text_color=PURPLE
        ).pack(
            anchor="w",
            pady=15
        )

        grid = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        grid.pack(fill="x")

        self.display_anime_cards(
            recommended[:24],
            grid
        )

    # =====================================================
    # SEARCH
    # =====================================================

    def perform_search(self):

        query = self.search_var.get().strip()

        if not query:
            return

        self.clear_content()

        self.heading(
            "Search Results",
            f"Showing results for: {query}"
        )

        self.search_status = ctk.CTkLabel(
            self.content,
            text="Searching anime...",
            font=(FONT_MAIN, 13),
            text_color=MUTED
        )

        self.search_status.pack(
            anchor="w",
            pady=15
        )

        self.search_token += 1
        current_token = self.search_token

        def worker():

            try:
                results = search_anime(query)

                self.after(
                    0,
                    lambda: self.finish_search(
                        results,
                        current_token
                    )
                )

            except Exception as error:

                print("Search error:", error)

                self.after(
                    0,
                    lambda: self.finish_search(
                        [],
                        current_token
                    )
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def finish_search(self, results, token):

        if token != self.search_token:
            return

        if not self.winfo_exists():
            return

        if not hasattr(self, "search_status"):
            return

        if not self.search_status.winfo_exists():
            return

        self.search_status.destroy()

        if not results:

            ctk.CTkLabel(
                self.content,
                text="No anime found. Try another title.",
                font=(FONT_MAIN, 14),
                text_color=MUTED
            ).pack(
                anchor="w",
                pady=20
            )

            return

        grid = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        grid.pack(
            fill="x",
            pady=10
        )

        self.display_anime_cards(
            results[:24],
            grid
        )

    # =====================================================
    # ANIME CARDS
    # =====================================================

    def display_anime_cards(
        self,
        anime_list,
        parent,
        collection=None
    ):

        for widget in parent.winfo_children():
            widget.destroy()

        for index, anime in enumerate(anime_list):

            card = ctk.CTkFrame(
                parent,
                width=190,
                height=385,
                corner_radius=16,
                fg_color=CARD,
                border_width=1,
                border_color=CARD_HOVER
            )

            card.grid(
                row=index // 4,
                column=index % 4,
                padx=8,
                pady=12,
                sticky="n"
            )

            card.grid_propagate(False)

            # POSTER

            poster_label = ctk.CTkLabel(
                card,
                text="Loading poster...",
                width=150,
                height=185,
                fg_color="#251A38",
                corner_radius=10,
                text_color=MUTED
            )

            poster_label.pack(
                padx=12,
                pady=(12, 8)
            )

            # TITLE

            ctk.CTkLabel(
                card,
                text=anime.get("title", "Unknown"),
                font=(FONT_MAIN, 12, "bold"),
                text_color=WHITE,
                wraplength=160,
                justify="left"
            ).pack(
                anchor="w",
                padx=13,
                pady=(3, 2)
            )

            # SCORE

            score = anime.get("score")

            score_text = (
                f"★ {score}"
                if score is not None
                else "★ Not rated"
            )

            ctk.CTkLabel(
                card,
                text=score_text,
                font=(FONT_MAIN, 11),
                text_color=PURPLE
            ).pack(
                anchor="w",
                padx=13
            )

            # GENRES

            genres = anime.get("genres", "")

            ctk.CTkLabel(
                card,
                text=genres[:40] if genres else "Anime",
                font=(FONT_MAIN, 9),
                text_color=MUTED,
                wraplength=160
            ).pack(
                anchor="w",
                padx=13,
                pady=(2, 5)
            )

            # COLLECTION ACTIONS

            if collection:

                ctk.CTkButton(
                    card,
                    text="Remove",
                    height=30,
                    width=150,
                    corner_radius=9,
                    fg_color="#633448",
                    hover_color="#853D58",
                    text_color=WHITE,
                    font=(FONT_MAIN, 11),
                    command=lambda a=anime, c=collection:
                        self.delete_saved_anime(a, c)
                ).pack(
                    padx=10,
                    pady=(2, 8)
                )

            else:

                action_frame = ctk.CTkFrame(
                    card,
                    fg_color="transparent"
                )

                action_frame.pack(
                    fill="x",
                    padx=8,
                    pady=(2, 7)
                )

                ctk.CTkButton(
                    action_frame,
                    text="♡",
                    width=70,
                    height=30,
                    corner_radius=9,
                    fg_color="#633448",
                    hover_color="#853D58",
                    text_color=WHITE,
                    font=("Arial", 17),
                    command=lambda a=anime:
                        self.save_anime_to_collection(
                            a,
                            "Favourites"
                        )
                ).pack(
                    side="left",
                    padx=3,
                    expand=True,
                    fill="x"
                )

                ctk.CTkButton(
                    action_frame,
                    text="▣",
                    width=70,
                    height=30,
                    corner_radius=9,
                    fg_color="#40305C",
                    hover_color="#65468C",
                    text_color=WHITE,
                    font=("Arial", 15),
                    command=lambda a=anime:
                        self.save_anime_to_collection(
                            a,
                            "Watchlist"
                        )
                ).pack(
                    side="left",
                    padx=3,
                    expand=True,
                    fill="x"
                )

            # POSTER THREAD

            threading.Thread(
                target=self.load_card_poster,
                args=(anime, poster_label),
                daemon=True
            ).start()


    # =====================================================
    # POSTER LOADING
    # =====================================================

    def load_card_poster(self, anime, poster_label):

        try:

            poster = get_poster(
                anime["mal_id"],
                anime.get("image_url", "")
            )

            if poster is None:
                return

            poster = poster.convert("RGB").copy()

            self.after(
                0,
                lambda: self.display_card_poster(
                    poster_label,
                    poster
                )
            )

        except Exception as error:

            print("Poster display error:", error)

    def display_card_poster(self, poster_label, poster):

        try:

            if not poster_label.winfo_exists():
                return

            poster_image = ctk.CTkImage(
                light_image=poster,
                dark_image=poster,
                size=(150, 215)
            )

            poster_label.configure(
                image=poster_image,
                text=""
            )

            self.poster_refs.append(poster_image)

        except Exception as error:

            print("Poster UI error:", error)

    # =====================================================
    # PROFILE PAGE
    # =====================================================

    def show_profile(self):

        self.clear_content()

        profile = get_local_profile()

        self.heading(
            "Your Anime Profile",
            "Create your own anime identity."
        )

        details = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=18
        )

        details.pack(
            fill="x",
            pady=20
        )

        ctk.CTkLabel(
            details,
            text="Personal Details",
            font=("Georgia", 22, "bold"),
            text_color=WHITE
        ).pack(
            anchor="w",
            padx=25,
            pady=(20, 15)
        )

        ctk.CTkLabel(
            details,
            text="Your Name",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25
        )

        self.profile_name = ctk.CTkEntry(
            details,
            width=350,
            height=42,
            placeholder_text="Enter your name"
        )

        self.profile_name.pack(
            anchor="w",
            padx=25,
            pady=8
        )

        self.profile_name.insert(
            0,
            profile["name"]
        )

        ctk.CTkLabel(
            details,
            text="Your Age",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25,
            pady=(10, 0)
        )

        self.profile_age = ctk.CTkEntry(
            details,
            width=350,
            height=42,
            placeholder_text="Enter your age"
        )

        self.profile_age.pack(
            anchor="w",
            padx=25,
            pady=8
        )

        if profile["age"] is not None:

            self.profile_age.insert(
                0,
                str(profile["age"])
            )

        # GENRES

        ctk.CTkLabel(
            details,
            text="Favourite Anime Genres",
            font=("Georgia", 20, "bold"),
            text_color=WHITE
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 8)
        )

        ctk.CTkLabel(
            details,
            text="Select all the genres you enjoy watching.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 12)
        )

        genres = [
            "Action",
            "Romance",
            "Comedy",
            "Fantasy",
            "Horror",
            "Mystery",
            "Thriller",
            "Adventure",
            "Drama",
            "Sci-Fi",
            "Slice of Life",
            "Sports"
        ]

        self.genre_vars = {}

        genre_frame = ctk.CTkFrame(
            details,
            fg_color="transparent"
        )

        genre_frame.pack(
            fill="x",
            padx=20,
            pady=5
        )

        for index, genre in enumerate(genres):

            variable = ctk.BooleanVar(
                value=genre in profile["genres"]
            )

            self.genre_vars[genre] = variable

            checkbox = ctk.CTkCheckBox(
                genre_frame,
                text=genre,
                variable=variable,
                text_color=WHITE,
                fg_color=PURPLE,
                hover_color="#8058E8",
                border_color=MUTED
            )

            checkbox.grid(
                row=index // 3,
                column=index % 3,
                sticky="w",
                padx=10,
                pady=12
            )

        self.profile_message = ctk.CTkLabel(
            details,
            text="",
            text_color="#8BD5A5"
        )

        self.profile_message.pack(pady=10)

        ctk.CTkButton(
            details,
            text="SAVE CHANGES",
            width=200,
            height=45,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=self.save_profile_changes
        ).pack(
            anchor="w",
            padx=25,
            pady=(5, 25)
        )

    def save_profile_changes(self):

        name = self.profile_name.get().strip()
        age_text = self.profile_age.get().strip()

        if not name:

            self.profile_message.configure(
                text="Please enter your name.",
                text_color="#F28B9B"
            )

            return

        if not age_text.isdigit() or not 1 <= int(age_text) <= 120:

            self.profile_message.configure(
                text="Please enter a valid age.",
                text_color="#F28B9B"
            )

            return

        selected_genres = [
            genre
            for genre, variable in self.genre_vars.items()
            if variable.get()
        ]

        success = save_local_profile(
            name,
            int(age_text),
            selected_genres
        )

        if success:

            self.profile_message.configure(
                text="Your profile has been saved successfully!",
                text_color="#8BD5A5"
            )

        else:

            self.profile_message.configure(
                text="Unable to save your profile. Please try again.",
                text_color="#F28B9B"
            )

    # =====================================================
    # SETTINGS PAGE
    # =====================================================

    def show_settings(self):

        self.clear_content()

        self.heading(
            "Settings",
            "Make OkatuLens feel like your own space."
        )

        settings_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=18
        )

        settings_card.pack(
            fill="x",
            pady=20
        )

        ctk.CTkLabel(
            settings_card,
            text="Appearance",
            font=("Georgia", 21, "bold"),
            text_color=WHITE
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 8)
        )

        ctk.CTkLabel(
            settings_card,
            text="Choose your preferred theme.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

        self.theme_choice = ctk.StringVar(
            value="dark"
        )

        theme_menu = ctk.CTkOptionMenu(
            settings_card,
            values=["dark", "light", "system"],
            variable=self.theme_choice,
            command=self.change_theme,
            fg_color=PURPLE,
            button_color="#8058E8",
            button_hover_color="#6841C4",
            text_color="#171020"
        )

        theme_menu.pack(
            anchor="w",
            padx=25,
            pady=(0, 25)
        )

    def change_theme(self, theme):

        ctk.set_appearance_mode(theme)

    # =====================================================
    # LOGIN PAGE - OPTIONAL
    # =====================================================

    def show_login(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.login_frame = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        self.login_frame.pack(
            fill="both",
            expand=True
        )

        panel = ctk.CTkFrame(
            self.login_frame,
            width=430,
            height=570,
            corner_radius=24,
            fg_color=CARD,
            border_width=1,
            border_color=CARD_HOVER
        )

        panel.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        panel.pack_propagate(False)

        ctk.CTkLabel(
            panel,
            text="✦ OKATULENS",
            font=("Georgia", 30, "bold"),
            text_color=WHITE
        ).pack(pady=(35, 8))

        ctk.CTkLabel(
            panel,
            text="YOUR ANIME DISCOVERY UNIVERSE",
            font=(FONT_MAIN, 10, "bold"),
            text_color=PURPLE
        ).pack(pady=(0, 25))

        ctk.CTkLabel(
            panel,
            text="Welcome back",
            font=("Georgia", 25, "bold"),
            text_color=WHITE
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            panel,
            text="Sign in to continue your anime journey.",
            text_color=MUTED
        ).pack(pady=(0, 20))

        self.login_email = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Email address"
        )

        self.login_email.pack(pady=8)

        self.login_password = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Password",
            show="*"
        )

        self.login_password.pack(pady=8)

        self.login_message = ctk.CTkLabel(
            panel,
            text="",
            text_color="#F28B9B",
            wraplength=320
        )

        self.login_message.pack(pady=5)

        ctk.CTkButton(
            panel,
            text="SIGN IN",
            width=320,
            height=45,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=self.handle_login
        ).pack(pady=12)

        ctk.CTkButton(
            panel,
            text="Create a new account",
            width=320,
            fg_color="transparent",
            hover_color=CARD_HOVER,
            text_color=PURPLE,
            command=self.show_register
        ).pack(pady=(0, 25))

    # =====================================================
    # REGISTER PAGE
    # =====================================================

    def show_register(self):

        for widget in self.winfo_children():
            widget.destroy()

        panel = ctk.CTkFrame(
            self,
            width=450,
            height=590,
            corner_radius=24,
            fg_color=CARD,
            border_width=1,
            border_color=CARD_HOVER
        )

        panel.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        panel.pack_propagate(False)

        ctk.CTkLabel(
            panel,
            text="JOIN OKATULENS",
            font=("Georgia", 27, "bold"),
            text_color=WHITE
        ).pack(pady=(35, 10))

        ctk.CTkLabel(
            panel,
            text="Create your personal anime universe.",
            text_color=MUTED
        ).pack(pady=(0, 20))

        self.register_username = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Username"
        )

        self.register_username.pack(pady=8)

        self.register_email = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Email address"
        )

        self.register_email.pack(pady=8)

        self.register_password = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Password (minimum 8 characters)",
            show="*"
        )

        self.register_password.pack(pady=8)

        self.register_confirm = ctk.CTkEntry(
            panel,
            width=320,
            height=45,
            placeholder_text="Confirm password",
            show="*"
        )

        self.register_confirm.pack(pady=8)

        self.register_message = ctk.CTkLabel(
            panel,
            text="",
            text_color="#F28B9B",
            wraplength=320
        )

        self.register_message.pack(pady=5)

        ctk.CTkButton(
            panel,
            text="CREATE ACCOUNT",
            width=320,
            height=45,
            fg_color=PURPLE,
            hover_color="#8058E8",
            text_color="#171020",
            command=self.handle_register
        ).pack(pady=12)

        ctk.CTkButton(
            panel,
            text="Already have an account? Sign in",
            width=320,
            fg_color="transparent",
            hover_color=CARD_HOVER,
            text_color=PURPLE,
            command=self.show_login
        ).pack(pady=(0, 20))

    # =====================================================
    # LOGIN ACTION
    # =====================================================

    def handle_login(self):

        email = self.login_email.get().strip()
        password = self.login_password.get()

        if not email or not password:

            self.login_message.configure(
                text="Please enter your email and password."
            )

            return

        user = login_user(
            email,
            password
        )

        if user:

            self.current_user = user

            theme = get_user_theme(
                user["user_id"]
            )

            ctk.set_appearance_mode(theme)

            self.open_dashboard()

        else:

            self.login_message.configure(
                text="Incorrect email or password."
            )

    # =====================================================
    # REGISTER ACTION
    # =====================================================

    def handle_register(self):

        username = self.register_username.get().strip()
        email = self.register_email.get().strip()
        password = self.register_password.get()
        confirm = self.register_confirm.get()

        if not username or not email or not password or not confirm:

            self.register_message.configure(
                text="Please complete all fields."
            )

            return

        if password != confirm:

            self.register_message.configure(
                text="Passwords do not match."
            )

            return

        success, message = register_user(
            email,
            username,
            password
        )

        if success:

            self.show_login()

            self.login_email.insert(
                0,
                email
            )

            self.login_message.configure(
                text="Account created! Please sign in.",
                text_color="#8BD5A5"
            )

        else:

            self.register_message.configure(
                text=message
            )

    # =====================================================
    # DASHBOARD
    # =====================================================

    def open_dashboard(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.create_layout()
        self.navigate("Home")

    def logout(self):

        self.current_user = None
        self.show_login()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app = OkatuLens()
    app.mainloop()
