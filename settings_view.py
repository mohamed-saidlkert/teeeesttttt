import os
import logging
import customtkinter as ctk
from PIL import Image
from typing import Optional, Callable

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Shared icons directory
ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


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


class SettingsView(ctk.CTkFrame):
    """Vue des paramètres avec informations de profil"""
    
    THEME = {
        "bg": "#F0F4F9",
        "primary": "#166FFF",
        "text_dark": "#28313F",
        "text_gray": "#9CA3AF",
        "text_medium": "#6B7280",
        "text_light": "#9EA5B1",
        "white": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "input_bg": "#F0F4F9",
        "border": "#E5E7EB",
        "blue": "#4B9EFF",
        "yellow": "#FCD34D",
        "red": "#EF4444",
    }

    # Animation params (same as Header)
    _ANIM_STEPS = 4
    _ANIM_INTERVAL_MS = 12
    BORDER_COLOR_FOCUS = "#166FFF"  # blue
    BORDER_WIDTH_FOCUS = 3
    BORDER_WIDTH_NORMAL = 0

    def __init__(self, parent, user_data=None, on_save_callback: Optional[Callable] = None, **kwargs):
        """
        Initialiser la vue des paramètres
        
        Args:
            parent: Widget parent
            user_data: Dictionnaire contenant les données utilisateur
            on_save_callback: Fonction à appeler lors de la sauvegarde
        """
        super().__init__(parent, **kwargs)
        self.configure(fg_color=self.THEME["bg"], corner_radius=0)
        self.pack(fill="both", expand=True)
        self._icon_cache = {}
        self.on_save_callback = on_save_callback
        
        # Données utilisateur par défaut
        self.user_data = user_data or {
            "first_name": "MOHAMED",
            "last_name": "SAID",
            "title": "PDG / CEO",
            "email": "MOHAMED.SAID@TECHMANAGE.COM",
            "phone": "+212 600-112233",
            "age": "34",
            "role": "ADMIN",
            "password": "•••••••••••"
        }
        
        # Sauvegarder les données initiales pour le reset
        self.original_data = self.user_data.copy()
        
        # Variables pour les champs
        self.first_name_var = ctk.StringVar(value=self.user_data.get("first_name", ""))
        self.last_name_var = ctk.StringVar(value=self.user_data.get("last_name", ""))
        self.title_var = ctk.StringVar(value=self.user_data.get("title", ""))
        self.email_var = ctk.StringVar(value=self.user_data.get("email", ""))
        self.phone_var = ctk.StringVar(value=self.user_data.get("phone", ""))
        self.age_var = ctk.StringVar(value=self.user_data.get("age", ""))
        self.role_var = ctk.StringVar(value=self.user_data.get("role", "ADMIN"))
        self.password_var = ctk.StringVar(value=self.user_data.get("password", "•••••••••••"))
        
        self._create_ui()

    def _create_ui(self):
        """Créer l'interface utilisateur"""
        # Container principal scrollable SANS padding
        main_scrollable = ctk.CTkScrollableFrame(
            self, 
            fg_color=self.THEME["bg"],
            scrollbar_button_color=self.THEME["text_light"],
            scrollbar_button_hover_color=self.THEME["text_medium"]
        )
        main_scrollable.pack(fill="both", expand=True)

        # Container avec padding DANS le scrollable
        main_padding_frame = ctk.CTkFrame(main_scrollable, fg_color="transparent")
        main_padding_frame.pack(fill="both", expand=True, padx=40, pady=40)

        # AJOUTER: Permettre de retirer le focus en cliquant sur le fond
        def remove_focus(event):
            self.focus_set()

        main_padding_frame.bind("<Button-1>", remove_focus)

        # Titre
        title_label = ctk.CTkLabel(
            main_padding_frame,
            text="SETTINGS",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title_label.pack(anchor="w", pady=(0, 35))
        # AJOUTER: Permettre de cliquer sur le titre pour retirer le focus
        title_label.bind("<Button-1>", remove_focus)

        # Container blanc pour le contenu
        content_container = ctk.CTkFrame(
            main_padding_frame,
            fg_color=self.THEME["white"],
            corner_radius=45,
            border_width=0
        )
        content_container.pack(fill="both", expand=True, padx=50)
        # AJOUTER: Permettre de cliquer sur le container blanc
        content_container.bind("<Button-1>", remove_focus)

        # Padding interne
        content_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=50, pady=50)
        # AJOUTER: Permettre de cliquer sur le content_frame
        content_frame.bind("<Button-1>", remove_focus)

        # Header: Profile Information avec icône
        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 40))
        # AJOUTER: Permettre de cliquer sur le header
        header_frame.bind("<Button-1>", remove_focus)

        # Icône de profil (cercle bleu avec empreinte digitale)
        icon_frame = ctk.CTkFrame(
            header_frame,
            fg_color=self.THEME["primary"],
            corner_radius=50,
            width=70,
            height=70
        )
        icon_frame.pack(side="left", padx=(0, 20))
        icon_frame.pack_propagate(False)

        # Charger l'icône de profil
        profile_icon = self._load_icon_image("fingerprint_white", size=(40, 40))
        if profile_icon:
            icon_label = ctk.CTkLabel(
                icon_frame,
                image=profile_icon,
                text="",
                fg_color="transparent"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")
            # AJOUTER: Permettre de cliquer sur l'icône
            icon_label.bind("<Button-1>", remove_focus)

        # Titre de la section
        section_title = ctk.CTkLabel(
            header_frame,
            text="PROFILE INFORMATION",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        section_title.pack(side="left", fill="x", expand=True)
        # AJOUTER: Permettre de cliquer sur le titre de section
        section_title.bind("<Button-1>", remove_focus)

        # Grid pour les champs de formulaire
        form_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True)
        # AJOUTER: Permettre de cliquer sur le form_frame
        form_frame.bind("<Button-1>", remove_focus)

        # Configuration de la grille (2 colonnes avec largeur uniforme)
        form_frame.grid_columnconfigure(0, weight=1, uniform="col")
        form_frame.grid_columnconfigure(1, weight=1, uniform="col")


        # Row 0: First Name | Last Name
        self._create_input_field(
            form_frame, "FIRST NAME", "user", 
            self.first_name_var, 0, 0, readonly=False
        )
        self._create_input_field(
            form_frame, "LAST NAME", "user", 
            self.last_name_var, 0, 1, readonly=False
        )

        # Row 1: Title | Email
        self._create_input_field(
            form_frame, "TITLE", "briefcase", 
            self.title_var, 1, 0, readonly=False
        )
        self._create_input_field(
            form_frame, "EMAIL ADDRESS", "mail", 
            self.email_var, 1, 1, readonly=False
        )

        # Row 2: Phone Number | Age
        self._create_input_field(
            form_frame, "PHONE NUMBER", "phone", 
            self.phone_var, 2, 0, readonly=False
        )
        self._create_input_field(
            form_frame, "AGE", "calendar", 
            self.age_var, 2, 1, readonly=False, numeric_only=True  # <-- AJOUT ICI
        )

        # Row 3: System Role | Security Password
        self._create_input_field(
            form_frame, "SYSTEM ROLE (READ ONLY)", "lock_red", 
            self.role_var, 3, 0, readonly=True
        )
        self._create_input_field(
            form_frame, "SECURITY PASSWORD", "zap_yellow", 
            self.password_var, 3, 1, readonly=False, is_password=True
        )

        # Row 4: Boutons (colonne de droite uniquement)
        buttons_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        buttons_container.grid(row=4, column=1, sticky="e", padx=15, pady=(20, 12))

        # Bouton Reset
        reset_btn = ctk.CTkButton(
            buttons_container,
            text="RESET",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["input_bg"],
            hover_color="#EFEFF2",
            text_color="#6B7280",
            corner_radius=15,
            width=140,
            height=54,
            border_color=self.THEME["border"],
            border_width=1.5,
            command=self._reset_changes
        )
        reset_btn.pack(side="left", padx=(0, 15))

        # Bouton Apply Changes
        apply_btn = ctk.CTkButton(
            buttons_container,
            text="APPLY CHANGES",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["primary"],
            hover_color=self.THEME["blue"],
            text_color=self.THEME["white"],
            corner_radius=15,
            width=200,
            height=54,
            command=self._apply_changes
        )
        apply_btn.pack(side="left")

        # ==================== SYSTEM PREFERENCES ====================
        # Espacement entre les deux sections
        ctk.CTkFrame(main_padding_frame, fg_color="transparent", height=30).pack(fill="x")

        # Container blanc pour System Preferences
        preferences_container = ctk.CTkFrame(
            main_padding_frame,
            fg_color=self.THEME["white"],
            corner_radius=45,
            border_width=0
        )
        preferences_container.pack(fill="x", padx=50, pady=(40, 0))
        preferences_container.bind("<Button-1>", remove_focus)

        # Padding interne
        preferences_frame = ctk.CTkFrame(preferences_container, fg_color="transparent")
        preferences_frame.pack(fill="x", padx=50, pady=50)
        preferences_frame.bind("<Button-1>", remove_focus)

        # Header: System Preferences avec icône
        pref_header_frame = ctk.CTkFrame(preferences_frame, fg_color="transparent")
        pref_header_frame.pack(fill="x", pady=(0, 30))
        pref_header_frame.bind("<Button-1>", remove_focus)

        # Icône de préférences (cercle noir avec icône)
        pref_icon_frame = ctk.CTkFrame(
            pref_header_frame,
            fg_color=self.THEME["text_dark"],
            corner_radius=50,
            width=70,
            height=70
        )
        pref_icon_frame.pack(side="left", padx=(0, 20))
        pref_icon_frame.pack_propagate(False)

        # Charger l'icône de préférences
        preferences_icon = self._load_icon_image("settings", size=(40, 40))
        if preferences_icon:
            pref_icon_label = ctk.CTkLabel(
                pref_icon_frame,
                image=preferences_icon,
                text="",
                fg_color="transparent"
            )
            pref_icon_label.place(relx=0.5, rely=0.5, anchor="center")
            pref_icon_label.bind("<Button-1>", remove_focus)

        # Titre de la section
        pref_section_title = ctk.CTkLabel(
            pref_header_frame,
            text="SYSTEM PREFERENCES",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        pref_section_title.pack(side="left", fill="x", expand=True)
        pref_section_title.bind("<Button-1>", remove_focus)

        # Grid pour les préférences (2 colonnes)
        pref_grid = ctk.CTkFrame(preferences_frame, fg_color="transparent")
        pref_grid.pack(fill="x")
        pref_grid.bind("<Button-1>", remove_focus)

        pref_grid.grid_columnconfigure(0, weight=1)
        pref_grid.grid_columnconfigure(1, weight=1)

        # Dark Mode Interface (colonne gauche)
        self._create_toggle_preference(
            pref_grid, "DARK MODE INTERFACE", "moon_blue", 
            row=0, col=0
        )

        # System Language (colonne droite)
        self._create_language_preference(
            pref_grid, "SYSTEM LANGUAGE", "languages",
            row=0, col=1
        )


    def _create_toggle_preference(self, parent, label_text, icon_name, row, col):
        """Créer une préférence avec toggle switch"""
        # Frame pour la préférence
        pref_frame = ctk.CTkFrame(parent, fg_color="transparent")
        pref_frame.grid(row=row, column=col, sticky="ew", padx=15, pady=12)

        # Container principal avec l'icône, le texte et le toggle
        container = ctk.CTkFrame(
            pref_frame,
            fg_color="#F9FAFB",
            corner_radius=30,
            height=155
        )
        container.pack(fill="x")
        container.pack_propagate(False)

        # Container pour l'icône (cercle bleu)
        icon_container = ctk.CTkFrame(
            container,
            fg_color="#DBEAFE",
            corner_radius=16,
            width=50,
            height=50
        )
        icon_container.pack(side="left", anchor="n", padx=(20, 10), pady=(20, 0))
        icon_container.pack_propagate(False)

        # Icône moon
        icon_img = self._load_icon_image(icon_name, size=(24, 24))
        if icon_img:
            icon_label = ctk.CTkLabel(
                icon_container,
                image=icon_img,
                text="",
                fg_color="transparent"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Texte du label
        label = ctk.CTkLabel(
            container,
            text=label_text,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        label.pack(side="left", anchor="n", padx=(10, 0), pady=(25, 0))

        # Toggle switch personnalisé
        self.dark_mode_var = ctk.BooleanVar(value=False)
        
        # Container du toggle (le fond gris/bleu)
        toggle_container = ctk.CTkFrame(
            container,
            fg_color="#E5E7EB",
            corner_radius=100,
            width=60,
            height=32,
            cursor="hand2"
        )
        toggle_container.pack(side="right", anchor="n", padx=30, pady=(25, 0))
        toggle_container.pack_propagate(False)
        
        # Le cercle blanc qui bouge
        toggle_circle = ctk.CTkFrame(
            toggle_container,
            fg_color=self.THEME["white"],
            corner_radius=50,
            width=23,
            height=23
        )
        toggle_circle.place(x=5, y=4.5)
        
        # Fonction pour animer le toggle
        def toggle_switch(event=None):
            current = self.dark_mode_var.get()
            self.dark_mode_var.set(not current)
            
            if self.dark_mode_var.get():
                # État ON - cercle à droite, fond bleu
                toggle_circle.place(x=31, y=4.5)
                toggle_container.configure(fg_color=self.THEME["primary"])
            else:
                # État OFF - cercle à gauche, fond gris
                toggle_circle.place(x=5, y=4.5)
                toggle_container.configure(fg_color="#E5E7EB")
        
        # Rendre le toggle cliquable
        toggle_container.bind("<Button-1>", toggle_switch)
        toggle_circle.bind("<Button-1>", toggle_switch)
        
        

    def _create_language_preference(self, parent, label_text, icon_name, row, col):
        """Créer une préférence pour la sélection de langue"""
        # Frame pour la préférence
        pref_frame = ctk.CTkFrame(parent, fg_color="transparent")
        pref_frame.grid(row=row, column=col, sticky="ew", padx=15, pady=12)

        # Container principal avec l'icône, le texte et les boutons
        container = ctk.CTkFrame(
            pref_frame,
            fg_color="#F9FAFB",
            corner_radius=30,
            height=155
        )
        container.pack(fill="x")
        container.pack_propagate(False)

        # Frame interne pour organiser le contenu verticalement
        inner_frame = ctk.CTkFrame(container, fg_color="transparent")
        inner_frame.pack(fill="both", expand=True, padx=(20,10), pady=15)

        # LIGNE 1: Icône + Texte
        top_frame = ctk.CTkFrame(inner_frame, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 10))

        # Container pour l'icône (cercle bleu)
        icon_container = ctk.CTkFrame(
            top_frame,
            fg_color="#DBEAFE",
            corner_radius=16,
            width=50,
            height=50
        )
        icon_container.pack(side="left", padx=(0, 10))
        icon_container.pack_propagate(False)

        # Icône globe
        icon_img = self._load_icon_image(icon_name, size=(24, 24))
        if icon_img:
            icon_label = ctk.CTkLabel(
                icon_container,
                image=icon_img,
                text="",
                fg_color="transparent"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Texte du label
        label = ctk.CTkLabel(
            top_frame,
            text=label_text,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        label.pack(side="left")

        # LIGNE 2: Frame pour les boutons de langue (prend toute la largeur)
        buttons_container = ctk.CTkFrame(
            inner_frame, 
            fg_color="#E5E7EB",
            corner_radius=18,
            height=110
        )
        buttons_container.pack(fill="x", padx=60 , pady=(10, 0))
        buttons_container.pack_propagate(False)

        # Variable pour la langue sélectionnée
        self.language_var = ctk.StringVar(value="EN")

        def select_language(lang):
            self.language_var.set(lang)
            # Mettre à jour l'apparence des boutons
            if lang == "EN":
                en_btn.configure(
                    fg_color=self.THEME["white"],
                    text_color=self.THEME["text_dark"]
                )
                # Afficher l'icône check pour EN
                if hasattr(en_btn, '_check_icon_label'):
                    en_btn._check_icon_label.place(x=15, y=13)
                fr_btn.configure(
                    fg_color="transparent",
                    text_color=self.THEME["text_medium"]
                )
                # Cacher l'icône check pour FR
                if hasattr(fr_btn, '_check_icon_label'):
                    fr_btn._check_icon_label.place_forget()
            else:
                fr_btn.configure(
                    fg_color=self.THEME["white"],
                    text_color=self.THEME["text_dark"]
                )
                # Afficher l'icône check pour FR
                if hasattr(fr_btn, '_check_icon_label'):
                    fr_btn._check_icon_label.place(x=15, y=13)
                en_btn.configure(
                    fg_color="transparent",
                    text_color=self.THEME["text_medium"]
                )
                # Cacher l'icône check pour EN
                if hasattr(en_btn, '_check_icon_label'):
                    en_btn._check_icon_label.place_forget()

        # Bouton EN (prend la moitié gauche)
        en_btn = ctk.CTkButton(
            buttons_container,
            text="EN",  # Retirer le ✓
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["white"],
            text_color=self.THEME["text_dark"],
            hover_color="#F3F4F6",
            corner_radius=15,
            height=46,
            command=lambda: select_language("EN")
        )
        en_btn.place(relx=0.02, rely=0.5, anchor="w", relwidth=0.47)
        
        # Ajouter l'icône check au bouton EN
        check_icon = self._load_icon_image("check_blue", size=(16, 16))  # Utilisez le nom de votre icône
        if check_icon:
            check_label_en = ctk.CTkLabel(
                en_btn,
                image=check_icon,
                text="",
                fg_color="transparent"
            )
            check_label_en.place(x=15, y=13)
            en_btn._check_icon_label = check_label_en

        # Bouton FR (prend la moitié droite)
        fr_btn = ctk.CTkButton(
            buttons_container,
            text="FR",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="transparent",
            text_color=self.THEME["text_medium"],
            hover_color="#F3F4F6",
            corner_radius=15,
            height=45,
            command=lambda: select_language("FR")
        )
        fr_btn.place(relx=0.98, rely=0.5, anchor="e", relwidth=0.47)
        
        # Ajouter l'icône check au bouton FR (cachée par défaut)
        if check_icon:
            check_label_fr = ctk.CTkLabel(
                fr_btn,
                image=check_icon,
                text="",
                fg_color="transparent"
            )
            fr_btn._check_icon_label = check_label_fr


        # Bouton EN (prend la moitié gauche)
        en_btn = ctk.CTkButton(
            buttons_container,
            text="EN",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["white"],
            text_color=self.THEME["text_dark"],
            hover_color="#F3F4F6",
            corner_radius=15,
            height=46,
            command=lambda: select_language("EN")
        )
        en_btn.place(relx=0.02, rely=0.5, anchor="w", relwidth=0.47)

        # Bouton FR (prend la moitié droite)
        fr_btn = ctk.CTkButton(
            buttons_container,
            text="FR",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="transparent",
            text_color=self.THEME["text_medium"],
            hover_color="#F3F4F6",
            corner_radius=15,
            height=45,
            command=lambda: select_language("FR")
        )
        fr_btn.place(relx=0.98, rely=0.5, anchor="e", relwidth=0.47)


    def _create_input_field(self, parent, label_text, icon_name, variable, row, col, readonly=False, is_password=False, numeric_only=False):
        """Créer un champ de saisie avec label et icône"""
        # Frame pour le champ
        field_frame = ctk.CTkFrame(parent, fg_color="transparent")
        field_frame.grid(row=row, column=col, sticky="ew", padx=15, pady=12)

        # Label avec icône
        label_frame = ctk.CTkFrame(field_frame, fg_color="transparent")
        label_frame.pack(fill="x", pady=(0, 8))

        # Icône du label
        icon_img = self._load_icon_image(icon_name, size=(14, 14))
        if icon_img:
            icon_label = ctk.CTkLabel(
                label_frame,
                image=icon_img,
                text="",
                fg_color="transparent"
            )
            icon_label.pack(side="left", padx=(0, 8))

        # Texte du label
        label = ctk.CTkLabel(
            label_frame,
            text=label_text,
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["text_light"],
            anchor="w"
        )
        label.pack(side="left")

        # Frame container avec bordure animée
        container = ctk.CTkFrame(
            field_frame,
            fg_color=self.THEME["input_bg"],
            corner_radius=18,
            border_width=0,
            border_color=self.THEME["input_bg"],
            height=60
        )
        container.pack(fill="x")
        container.pack_propagate(False)

        # Stocker l'état d'animation
        container._border_progress = 0.0
        container._border_anim_job = None

        # VALIDATION POUR CHIFFRES UNIQUEMENT
        if numeric_only:
            def validate_numeric(new_value):
                # Permettre une chaîne vide
                if new_value == "":
                    return True
                # Vérifier si c'est uniquement des chiffres
                return new_value.isdigit()

            vcmd = (self.register(validate_numeric), '%P')
        else:
            vcmd = None

        # Entry TRANSPARENT à l'intérieur avec pack()
        if readonly:
            entry = ctk.CTkEntry(
                container,
                textvariable=variable,
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                fg_color="transparent",
                text_color=self.THEME["text_medium"],
                border_width=0,
                state="readonly"
            )
        else:
            if is_password:
                entry = ctk.CTkEntry(
                    container,
                    textvariable=variable,
                    font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                    fg_color="transparent",
                    text_color=self.THEME["text_dark"],
                    border_width=0,
                    show="•",
                    validate="key",
                    validatecommand=vcmd if vcmd else None
                )
            else:
                entry = ctk.CTkEntry(
                    container,
                    textvariable=variable,
                    font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                    fg_color="transparent",
                    text_color=self.THEME["text_dark"],
                    border_width=0,
                    validate="key",
                    validatecommand=vcmd if vcmd else None
                )

            entry._original_value = variable.get()

            def on_focus_in(event):
                entry._original_value = variable.get()
                entry._saved = False
                self._set_border_progress(container, 1.0)

            def on_enter(event):
                entry._saved = True
                entry._original_value = variable.get()
                self.focus_set()
                return "break"

            def on_focus_out(event):
                self._set_border_progress(container, 0.0)
                if not getattr(entry, '_saved', False):
                    variable.set(entry._original_value)
                entry._saved = False

            entry.bind("<FocusIn>", on_focus_in)
            entry.bind("<Return>", on_enter)
            entry.bind("<FocusOut>", on_focus_out)

        # Pack l'entry avec MOINS de padding pour laisser l'espace aux bordures
        entry.pack(side="left", fill="both", expand=True, padx=18, pady=5)

        # Icône lock pour readonly
        if readonly:
            lock_icon = self._load_icon_image("lock", size=(16, 16))
            if lock_icon:
                lock_label = ctk.CTkLabel(
                    container,
                    image=lock_icon,
                    text="",
                    fg_color="transparent"
                )
                lock_label.pack(side="right", padx=18)

        # Rendre le container cliquable
        def focus_entry(event):
            if not readonly:
                try:
                    entry.focus_set()
                except Exception:
                    pass
                
        container.bind("<Button-1>", focus_entry)

    def _apply_changes(self):
        """Appliquer les modifications et sauvegarder"""
        # Mettre à jour les données utilisateur
        self.user_data["first_name"] = self.first_name_var.get()
        self.user_data["last_name"] = self.last_name_var.get()
        self.user_data["title"] = self.title_var.get()
        self.user_data["email"] = self.email_var.get()
        self.user_data["phone"] = self.phone_var.get()
        self.user_data["age"] = self.age_var.get()
        self.user_data["password"] = self.password_var.get()
        
        # Mettre à jour les données originales pour le prochain reset
        self.original_data = self.user_data.copy()
        
        logger.info(f"Settings applied and saved: {self.user_data}")
        logger.info(f"Real password: {self.password_var.get()}")
        
        # Appeler le callback si défini
        if self.on_save_callback:
            self.on_save_callback(self.user_data)

    def _reset_changes(self):
        """Réinitialiser tous les champs aux valeurs originales"""
        # Restaurer les valeurs originales
        self.first_name_var.set(self.original_data.get("first_name", ""))
        self.last_name_var.set(self.original_data.get("last_name", ""))
        self.title_var.set(self.original_data.get("title", ""))
        self.email_var.set(self.original_data.get("email", ""))
        self.phone_var.set(self.original_data.get("phone", ""))
        self.age_var.set(self.original_data.get("age", ""))
        self.password_var.set(self.original_data.get("password", "•••••••••••"))
        
        logger.info("Settings reset to original values")

    def _set_border_progress(self, container, target, instant=False):
        """Animate border progress value between 0..1 for a specific container."""
        if container._border_anim_job is not None:
            try:
                self.after_cancel(container._border_anim_job)
            except Exception:
                pass
            container._border_anim_job = None

        if instant:
            container._border_progress = float(target)
            self._apply_border_state(container)
            return

        # animate in steps
        start = container._border_progress
        steps = self._ANIM_STEPS
        def step(i):
            t = i / float(steps)
            prog = start + (target - start) * t
            container._border_progress = prog
            self._apply_border_state(container)
            if i < steps:
                container._border_anim_job = self.after(self._ANIM_INTERVAL_MS, lambda: step(i + 1))
            else:
                container._border_anim_job = None
        step(0)

    def _apply_border_state(self, container):
        """Apply border width and color according to container._border_progress."""
        p = max(0.0, min(1.0, float(container._border_progress)))

        # border width interpolated
        bw = int(round(self.BORDER_WIDTH_FOCUS * p))

        # border color interpolated depuis la couleur du fond (#F9FAFB) vers le bleu (#166FFF)
        color = lerp_color(self.THEME["input_bg"], self.BORDER_COLOR_FOCUS, p)

        try:
            # IMPORTANT: Configurer à la fois border_width ET border_color en même temps
            container.configure(
                border_width=bw,
                border_color=color if bw > 0 else self.THEME["input_bg"]
            )
            # Forcer le rafraîchissement visuel
            container.update_idletasks()
        except Exception as e:
            logger.error(f"Error applying border state: {e}")

    def _auto_save(self):
        """Sauvegarder automatiquement les modifications (méthode conservée pour compatibilité)"""
        # Cette méthode n'est plus utilisée mais conservée pour ne pas casser le code existant
        pass

    def _load_icon_image(self, base_name, size=(32, 32)):
        """Charger une image d'icône avec cache"""
        if not base_name:
            return None

        key = f"{base_name}_{size[0]}x{size[1]}"
        if key in self._icon_cache:
            return self._icon_cache[key]

        candidates = [
            f"{base_name}.png",
            f"{base_name}.jpg",
            f"{base_name}.jpeg",
            f"{base_name}_icon.png",
            f"{base_name}-icon.png"
        ]

        for name in candidates:
            p = os.path.join(ICONS_DIR, name)
            if os.path.exists(p):
                try:
                    img = Image.open(p).convert("RGBA")
                    img = img.resize(size, Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, size=size)
                    self._icon_cache[key] = ctk_img
                    logger.info(f"Successfully loaded icon: {p}")
                    return ctk_img
                except Exception as e:
                    logger.exception(f"Error loading icon {p}: {e}")
                    break

        self._icon_cache[key] = None
        return None

    def get_user_data(self):
        """Récupérer les données utilisateur actuelles"""
        return self.user_data.copy()

    def update_user_data(self, new_data):
        """Mettre à jour les données utilisateur"""
        self.user_data.update(new_data)
        self.original_data = self.user_data.copy()
        
        # Mettre à jour les variables
        self.first_name_var.set(self.user_data.get("first_name", ""))
        self.last_name_var.set(self.user_data.get("last_name", ""))
        self.title_var.set(self.user_data.get("title", ""))
        self.email_var.set(self.user_data.get("email", ""))
        self.phone_var.set(self.user_data.get("phone", ""))
        self.age_var.set(self.user_data.get("age", ""))
        self.role_var.set(self.user_data.get("role", "ADMIN"))
        self.password_var.set(self.user_data.get("password", "************"))


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Settings - Equipment Tracking System")
    root.geometry("1400x900")

    # Données utilisateur d'exemple
    user_data = {
        "first_name": "MOHAMED",
        "last_name": "SAID",
        "title": "PDG / CEO",
        "email": "Mohamed.said@techManage.com",
        "phone": "+212 600-112233",
        "age": "34",
        "role": "ADMIN",
        "password": "••••••••••••"
    }

    def on_save(data):
        print(f"User data saved: {data}")

    view = SettingsView(root, user_data=user_data, on_save_callback=on_save)

    root.mainloop()