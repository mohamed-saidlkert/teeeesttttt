import os
import logging
import customtkinter as ctk
from PIL import Image, ImageTk, ImageDraw

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def hex_to_rgb(hex_color: str):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def lerp_color(a_hex, b_hex, t: float):
    """Linear interpolation between two hex colors (t in [0,1])."""
    a = hex_to_rgb(a_hex)
    b = hex_to_rgb(b_hex)
    return rgb_to_hex(tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))


class Header(ctk.CTkFrame):
    ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))
    IMAGES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "images"))

    # Visual tuning
    HEIGHT = 56
    SEARCH_WIDTH = 560
    SEARCH_HEIGHT = 60
    SEARCH_CORNER = 16

    # Pill border when focused
    PILL_BORDER_COLOR = "#166FFF"  # blue
    PILL_BORDER_WIDTH_FOCUS = 3
    PILL_BORDER_WIDTH_NORMAL = 0
    PILL_BG = "#FFFFFF"  # search pill background (white)
    HEADER_BG = "#F0F4F9"

    # Animation params
    _ANIM_STEPS = 4
    _ANIM_INTERVAL_MS = 12  # total animation ~120ms

    def __init__(self, parent, on_search=None, **kwargs):
        super().__init__(parent, **kwargs)

        # Frame configuration - header background color set to #F0F4F9
        self.configure(fg_color=self.HEADER_BG, height=self.HEIGHT, corner_radius=0)
        # columns: 0=logo, 1=search (expand), 2=dark button, 3=profile container
        self.grid_columnconfigure(1, weight=1)

        self.on_search = on_search
        self._images = {}
        self.parent = parent

        # Animation state holders
        self._border_anim_job = None
        self._placeholder_anim_job = None
        self._border_progress = 0.0  # 0: normal, 1: focused
        self._placeholder_progress = 1.0  # 1: visible, 0: hidden (we start visible)

        self.create_search_bar()
        self.create_user_profile()

        # Global click to unfocus entry when clicking outside (fixed bind_all error)
        try:
            parent.bind("<Button-1>", self._on_global_click, add="+")
        except Exception:
            logger.exception("Could not bind global click on parent")
            
    def _round_image_corners(self, image, radius):
        """Arrondit les coins d'une image PIL."""
        # Créer un masque avec des coins arrondis
        mask = Image.new('L', image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), image.size], radius=radius, fill=255)

        # Appliquer le masque
        output = Image.new('RGBA', image.size, (0, 0, 0, 0))
        output.paste(image, (0, 0))
        output.putalpha(mask)

        return output

    def _load_image_candidates(self, directory, candidates, size=None, width=None, round_corners=None):
        for name in candidates:
            p = os.path.join(directory, name)
            if os.path.exists(p):
                try:
                    img = Image.open(p).convert("RGBA")
                    if width:
                        aspect_ratio = img.height / img.width
                        new_height = int(width * aspect_ratio)
                        resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
                        img = img.resize((width, new_height), resample)
                    elif size:
                        resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
                        img = img.resize(size, resample)

                    # Arrondir les coins si demandé
                    if round_corners:
                        img = self._round_image_corners(img, round_corners)

                    photo = ImageTk.PhotoImage(img)
                    self._images[p] = photo
                    return photo
                except Exception:
                    logger.exception("Error loading image %s", p)
        return None

    def create_search_bar(self):
        """Create the search pill with static icon and animated placeholder/border."""
        # initial border width = normal (no border)
        self.search_frame = ctk.CTkFrame(
            self,
            fg_color=self.PILL_BG,
            corner_radius=self.SEARCH_CORNER,
            height=self.SEARCH_HEIGHT,
            border_width=self.PILL_BORDER_WIDTH_NORMAL,
            border_color=self.PILL_BORDER_COLOR
        )
        self.search_frame.grid(row=0, column=1, padx=(40, 10), pady=14, sticky="w")
        self.search_frame.configure(width=self.SEARCH_WIDTH)
        self.search_frame.grid_propagate(False)
        self.search_frame.grid_columnconfigure(1, weight=1)

        # Static search icon
        search_icon = self._load_image_candidates(
            self.ICONS_DIR,
            ["search.png", "icon-search.png", "search_icon.png"],
            size=(36, 36)
        )
        if search_icon:
            icon_label = ctk.CTkLabel(self.search_frame, image=search_icon, text="", fg_color=self.PILL_BG)
            icon_label.grid(row=0, column=0, padx=(25, 8), pady=(17, 17))
        else:
            icon_label = ctk.CTkLabel(self.search_frame, text="🔍", fg_color=self.PILL_BG, font=ctk.CTkFont(size=18))
            icon_label.grid(row=0, column=0, padx=(25, 8), pady=(17, 17))

        # Entry: we won't use CTkEntry's placeholder_text because we animate our own placeholder label.
        # Fixed: weight must be "normal" or "bold" only (not "900")
        inter_font = ctk.CTkFont(family="Inter", size=18, weight="bold")
        self.search_entry = ctk.CTkEntry(
            master=self.search_frame,
            placeholder_text="",  # managed manually
            fg_color=self.PILL_BG,
            border_width=0,
            font=inter_font,
            text_color="#111827",
            width=self.SEARCH_WIDTH - 120
        )
        self.search_entry.grid(row=0, column=1, padx=(0, 20), pady=(10, 10), sticky="ew")

        # Overlay placeholder label in the same grid cell (column 1), left aligned.
        placeholder_color = "#6B7280"  # gray used when fully visible
        # Start placeholder visible (progress=1 -> color=placeholder_color)
        self.placeholder_label = ctk.CTkLabel(
            self.search_frame,
            text="Search",
            font=inter_font,
            text_color=placeholder_color,
            fg_color=self.PILL_BG
        )
        # Place the placeholder_label in same grid cell and lift it above the entry
        self.placeholder_label.grid(row=0, column=1, padx=(4, 20), pady=(10, 10), sticky="w")
        self.placeholder_label.lift(self.search_entry)

        # Bind focus and content events
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_entry.bind("<KeyRelease>", self._on_search_key)

        # Bind Enter key
        self.search_entry.bind("<Return>", lambda e: self._perform_search())

        # Bind click on the entire search_frame to focus the entry
        def focus_entry(event):
            try:
                self.search_entry.focus_set()
            except Exception:
                pass
        
        self.search_frame.bind("<Button-1>", focus_entry)
        icon_label.bind("<Button-1>", focus_entry)
        self.placeholder_label.bind("<Button-1>", focus_entry)

        # Ensure placeholder initial state (visible)
        self._set_placeholder_progress(1.0, instant=True)
        self._set_border_progress(0.0, instant=True)

    def create_user_profile(self):
        """
        Create a separated dark mode button and a profile container.
        - Dark mode button and profile container are separate (distinct columns).
        - No strokes (border_width=0) for the dark button container and profile container.
        - Profile container: white background, corner_radius=16.
        - User name font: Inter Bold size 12px.
        """
        # Dark mode button (separate, no stroke) - CARRÉ
        dm_col = 2
        dm_btn_size = self.HEIGHT   # Même valeur pour width et height

        dark_btn_container = ctk.CTkFrame(
            self,
            width=dm_btn_size,   # Même valeur
            height=dm_btn_size,  # Même valeur
            corner_radius=16,
            fg_color="#FFFFFF",
            border_width=0,
        )
        dark_btn_container.grid(row=0, column=dm_col, padx=(10, 8), pady=14, sticky="e")
        dark_btn_container.grid_propagate(False)

        moon_icon = self._load_image_candidates(self.ICONS_DIR, ["moon.png", "dark_mode.png", "moon_icon.png"], size=(40, 40))
        if moon_icon:
            dark_mode_btn = ctk.CTkButton(
                dark_btn_container,
                image=moon_icon,
                text="",
                width=dm_btn_size - 8,   # Même valeur moins padding
                height=dm_btn_size - 8,  # Même valeur moins padding
                corner_radius=10,
                fg_color="#FFFFFF",
                hover_color="#F3F4F6",
                border_width=0,
                command=lambda: None
            )
        else:
            dark_mode_btn = ctk.CTkButton(
                dark_btn_container,
                text="🌙",
                width=dm_btn_size - 8,
                height=dm_btn_size - 8,
                corner_radius=10,
                fg_color="#FFFFFF",
                hover_color="#F3F4F6",
                border_width=0,
                command=lambda: None
            )
        dark_mode_btn.place(relx=0.5, rely=0.5, anchor="center")

        # Profile container (separate, no stroke)
        profile_col = 3
        profile_container = ctk.CTkFrame(
            self,
            fg_color="#FFFFFF",
            corner_radius=16,
            border_width=0,  # no stroke
            height=self.HEIGHT 
        )
        profile_container.grid(row=0, column=profile_col, padx=(6, 30), pady=8, sticky="e")
        profile_container.grid_propagate(False)

        # Inner layout for profile container: [user_info] [avatar]
        inner = ctk.CTkFrame(profile_container, fg_color="transparent")
        inner.grid(row=0, column=0, padx=12, pady=0)  # pady=0 au lieu de 8
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_rowconfigure(0, weight=1)  
        inner.place(relx=0.5, rely=0.5, anchor="center")

        # Fonts: Inter Bold size 12 for the name as requested
        user_name_font = ctk.CTkFont(family="Inter", size=13, weight="bold")
        user_role_font = ctk.CTkFont(family="Inter", size=11, weight="bold")

        user_info_frame = ctk.CTkFrame(inner, fg_color="transparent")
        user_info_frame.grid(row=0, column=0, sticky="nsew")
        

        user_name = ctk.CTkLabel(
            user_info_frame,
            text="MOHAMED SAID",
            font=user_name_font,
            text_color="#111827",
            height=14  # Forcer une hauteur réduite
        )
        user_name.pack(anchor="e", pady=(12,0))

        user_role = ctk.CTkLabel(
            user_info_frame,
            text="ADMIN",
            font=user_role_font,
            text_color="#7E838B",
            height=12  # Forcer une hauteur réduite
        )
        user_role.pack(anchor="e", pady=(5, 0))  # Ou essayer pady=(-2, 0) pour remonter

        avatar_size = 58
        avatar_corner_radius = 14
        avatar_frame = ctk.CTkFrame(
            inner,
            width=avatar_size,
            height=avatar_size,
            corner_radius=12,
            fg_color="transparent",
            border_width=0
        )
        avatar_frame.grid(row=0, column=1, padx=(12, 0), sticky="")
        avatar_frame.grid_propagate(False)

        avatar_img = self._load_image_candidates(
            self.IMAGES_DIR, 
            ["avatar.png", "user.png", "me.png"], 
            size=(avatar_size, avatar_size),
            round_corners=avatar_corner_radius
        )
        if avatar_img:
            avatar_label = ctk.CTkLabel(
                avatar_frame, 
                image=avatar_img, 
                text="",
                fg_color="transparent"
            )
            avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        else:
            avatar_label = ctk.CTkLabel(
                avatar_frame, 
                text="🙂", 
                font=ctk.CTkFont(size=20)
            )
            avatar_label.place(relx=0.5, rely=0.5, anchor="center")

    # ---------------------
    # Placeholder animation
    # ---------------------
    def _on_search_key(self, event=None):
        """Hide placeholder when content is present, show when empty (animated)."""
        try:
            content = self.search_entry.get()
            if content.strip() != "":
                # hide quickly if typing
                self._set_placeholder_progress(0.0)
            else:
                # show placeholder
                self._set_placeholder_progress(1.0)
        except Exception:
            pass

    def _on_search_focus_in(self, event=None):
        """Animate border in and hide placeholder."""
        # animate border to focused
        self._set_border_progress(1.0)
        # hide placeholder
        self._set_placeholder_progress(0.0)

    def _on_search_focus_out(self, event=None):
        """Animate border out; restore placeholder if empty."""
        self._set_border_progress(0.0)
        # show placeholder only if entry empty
        try:
            content = self.search_entry.get().strip()
        except Exception:
            content = ""
        if content == "":
            self._set_placeholder_progress(1.0)

    def _set_border_progress(self, target, instant=False):
        """Animate border progress value between 0..1."""
        if self._border_anim_job is not None:
            try:
                self.after_cancel(self._border_anim_job)
            except Exception:
                pass
            self._border_anim_job = None

        if instant:
            self._border_progress = float(target)
            self._apply_border_state()
            return

        # animate in steps
        start = self._border_progress
        steps = self._ANIM_STEPS
        def step(i):
            t = i / float(steps)
            # interpolate between start and target
            prog = start + (target - start) * t
            self._border_progress = prog
            self._apply_border_state()
            if i < steps:
                self._border_anim_job = self.after(self._ANIM_INTERVAL_MS, lambda: step(i + 1))
            else:
                self._border_anim_job = None
        step(0)

    def _apply_border_state(self):
        """Apply border width and color according to self._border_progress."""
        p = max(0.0, min(1.0, float(self._border_progress)))
        # border width interpolated
        bw = int(round(self.PILL_BORDER_WIDTH_FOCUS * p))
        # border color interpolated between pill bg (invisible) and the blue color
        color = lerp_color(self.PILL_BG, self.PILL_BORDER_COLOR, p)
        try:
            self.search_frame.configure(border_width=bw, border_color=color)
        except Exception:
            # Some CTk versions may not support dynamic border_color changes; ignore gracefully
            try:
                self.search_frame.configure(border_width=bw)
            except Exception:
                pass

    # ---------------------
    # Placeholder animation
    # ---------------------
    def _set_placeholder_progress(self, target, instant=False):
        """Animate placeholder visibility progress between 0..1 (1 visible)."""
        if self._placeholder_anim_job is not None:
            try:
                self.after_cancel(self._placeholder_anim_job)
            except Exception:
                pass
            self._placeholder_anim_job = None

        if instant:
            self._placeholder_progress = float(target)
            self._apply_placeholder_state()
            return

        start = self._placeholder_progress
        steps = self._ANIM_STEPS
        def step(i):
            t = i / float(steps)
            prog = start + (target - start) * t
            self._placeholder_progress = prog
            self._apply_placeholder_state()
            if i < steps:
                self._placeholder_anim_job = self.after(self._ANIM_INTERVAL_MS, lambda: step(i + 1))
            else:
                self._placeholder_anim_job = None
        step(0)

    def _apply_placeholder_state(self):
        """Apply placeholder label color based on self._placeholder_progress."""
        p = max(0.0, min(1.0, float(self._placeholder_progress)))
        # interpolate color from pill bg (invisible) to placeholder gray
        invisible = self.PILL_BG
        visible_color = "#6B7280"
        color = lerp_color(invisible, visible_color, p)
        try:
            self.placeholder_label.configure(text_color=color)
            # If fully hidden, lower the label so it doesn't intercept clicks
            if p <= 0.01:
                try:
                    self.placeholder_label.lower(self.search_entry)
                except Exception:
                    pass
            else:
                try:
                    self.placeholder_label.lift(self.search_entry)
                except Exception:
                    pass
        except Exception:
            pass

    # ---------------------
    # Focus / global clicks
    # ---------------------
    def _on_global_click(self, event):
        """
        When clicking anywhere, if the click is outside the search_frame, remove focus from entry.
        """
        try:
            x_root = event.x_root
            y_root = event.y_root

            sx = self.search_frame.winfo_rootx()
            sy = self.search_frame.winfo_rooty()
            sw = self.search_frame.winfo_width()
            sh = self.search_frame.winfo_height()

            inside = (sx <= x_root <= sx + sw) and (sy <= y_root <= sy + sh)
            if not inside:
                # move focus away (triggers FocusOut)
                try:
                    self.focus_set()
                except Exception:
                    pass
        except Exception:
            pass

    # ---------------------
    # Search behavior
    # ---------------------
    def _perform_search(self):
        """Read entry value and call on_search callback if provided."""
        query = ""
        try:
            query = self.search_entry.get().strip()
        except Exception:
            query = ""

        if callable(self.on_search):
            try:
                self.on_search(query)
            except Exception:
                logger.exception("Error in on_search callback")
        else:
            logger.info("Search triggered: %s", query)