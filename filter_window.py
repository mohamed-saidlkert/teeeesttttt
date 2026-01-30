import os
import logging
import customtkinter as ctk
from PIL import Image, ImageDraw

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


class FilterWindow(ctk.CTkToplevel):
    """Fenêtre de filtrage avec sélection multiple style pills horizontaux."""

    THEME = {
        "bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "pill_bg": "#F7F9FB",
        "white": "#FFFFFF",
        "primary": "#4081F5",
        "primary_hover": "#5899FA",
        "text_dark": "#0F1724",
        "text_gray": "#6B7280",
        "text_light_gray": "#9CA3AF",
        "border": "#E5E7EB",
        "pill_selected_bg": "#EFF6FF",
        "pill_selected_border": "#4081F5",
        "pill_unselected": "#FFFFFF"
    }

    def __init__(self, parent, on_apply=None, icons_dir=None, **kwargs):
        super().__init__(parent, **kwargs)

        if icons_dir:
            self.icons_dir = icons_dir
        else:
            self.icons_dir = ICONS_DIR

        self.geometry("700x650")
        self.title("")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.after(100, lambda: self.geometry(f"+{700}+{300}"))

        self.configure(fg_color=self.THEME["bg"])

        self.on_apply = on_apply
        self.filters = {
            "status": [],
            "category": [],
            "location": [],
            "warranty": []
        }
        
        # Stocker les options de chaque section
        self.filter_options = {}
        
        # Stocker les boutons "All"
        self.all_buttons = {}

        self._create_ui()

    def _create_ui(self):
        # Main container with rounded corners
        card = ctk.CTkFrame(self, fg_color=self.THEME["card_bg"], corner_radius=28)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(18, 8))

        # Icon container bleu
        icon_container = ctk.CTkFrame(header, width=50, height=50, corner_radius=14, fg_color=self.THEME["primary"])
        icon_container.pack(side="left", padx=(0, 8))
        icon_container.pack_propagate(False)

        icon_img = self._load_icon_image("filter_white", size=(26, 26))
        if not icon_img:
            icon_img = self._create_filter_square_icon(size=(26, 26))
        icon_label = ctk.CTkLabel(icon_container, image=icon_img, text="", fg_color="transparent")
        icon_label.image = icon_img
        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Title block
        title_block = ctk.CTkFrame(header, fg_color="transparent")
        title_block.pack(side="left", padx=(9, 0), anchor="w")

        title_label = ctk.CTkLabel(
            title_block,
            text="FILTER ENGINE",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        title_label.pack(anchor="w", pady=(7, 0))

        subtitle_label = ctk.CTkLabel(
            title_block,
            text="S E L E C T I O N   I N T E L L I G E N C E",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["primary"]
        )
        subtitle_label.pack(anchor="w", pady=(0, 10))
        
        separator = ctk.CTkFrame(card, fg_color=self.THEME["border"], height=1)
        separator.pack(fill="x", padx=28, pady=(10, 0))

        # Scrollable content
        content = ctk.CTkScrollableFrame(
            card, 
            fg_color="transparent",
            scrollbar_fg_color="transparent",
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color="#B3BAC2"
        )
        content.pack(fill="both", expand=True, padx=(20,5), pady=(10, 20))

        # Create filter sections
        self._create_filter_section(
            content,
            title="Asset Status",
            key="status",
            options=["Active", "Maintenance", "Retired", "Available"]
        )

        self._create_filter_section(
            content,
            title="Equipment Category",
            key="category",
            options=["PC", "Printer", "Phone", "Storage", "Monitor", "Keyboard"]
        )

        self._create_filter_section(
            content,
            title="Deployment Zone",
            key="location",
            options=["Office 105", "Office 201", "Office 302", "Reception", "IT Server Room", "Warehouse"]
        )

        self._create_filter_section(
            content,
            title="Style",
            key="warranty",
            options=["Regular", "Oversized", "Slim", "Relaxed", "Skinny", "Muscle"]
        )
        
        separator_bottom = ctk.CTkFrame(card, fg_color=self.THEME["border"], height=1)
        separator_bottom.pack(fill="x", padx=28, pady=(0, 10))

        # Bottom buttons
        bottom = ctk.CTkFrame(card, fg_color="transparent", height=70)
        bottom.pack(fill="x", padx=28, pady=(7, 10))
        bottom.pack_propagate(False)

        # Bouton Discard (à gauche)
        discard_btn = ctk.CTkButton(
            bottom,
            text="Discard".upper(),
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#FEF2F2",
            hover_color="#FEE5E5",
            text_color="#DD2A2A",
            border_width=1.5,
            border_color="#FEE5E5",
            corner_radius=14,
            width=140,
            height=54,
            command=self._discard
        )
        discard_btn.pack(side="left")

        # Bouton Reset (au milieu gauche)
        reset_btn = ctk.CTkButton(
            bottom,
            text="RESET",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["pill_bg"],
            hover_color="#EFEFF2",
            text_color="#6B7280",
            corner_radius=14,
            width=140,
            height=54,
            border_color=self.THEME["border"],
            border_width=1.5,
            command=self._reset_filters
        )
        reset_btn.pack(side="left", padx=(15, 15))

        # Bouton Apply (à droite)
        apply_btn = ctk.CTkButton(
            bottom,
            text="APPLY FILTERS",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["primary"],
            hover_color=self.THEME["primary_hover"],
            text_color=self.THEME["white"],
            corner_radius=16,
            width=340,
            height=54,
            command=self._apply_filters
        )
        apply_btn.pack(side="right")

    def _create_filter_section(self, parent, title, key, options):
        """Créer une section de filtres avec pills multi-sélection."""
        
        # Stocker les options pour cette section
        self.filter_options[key] = options
        
        # Section container
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=(0, 25))

        # Header avec titre et boutons Select All / Clear
        header_frame = ctk.CTkFrame(section, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 12))

        # Title
        title_label = ctk.CTkLabel(
            header_frame,
            text=title,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title_label.pack(side="left", anchor="w")

        # Bouton "Clear" avec style rouge
        clear_btn = ctk.CTkButton(
            header_frame,
            text="Clear",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#FEF2F2",
            hover_color="#FEE5E5",
            text_color="#DD2A2A",
            border_width=1.5,
            border_color="#FEE5E5",
            corner_radius=20,
            width=70,
            height=28,
            command=lambda: self._clear_section(key)
        )
        clear_btn.pack(side="right", padx=(10, 15))
        
        # Bouton "Select All" avec bordure bleue
        select_all_btn = ctk.CTkButton(
            header_frame,
            text="Select All",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#F3F7FE",
            hover_color="#D0E0FC",
            text_color=self.THEME["primary"],
            border_width=1.5,
            border_color="#DBE8FF",
            corner_radius=20,
            width=80,
            height=28,
            command=lambda: self._toggle_all(key)
        )
        select_all_btn.pack(side="right", padx=(0, 0))
        
        # Stocker l'élément "Select All" pour mise à jour future si nécessaire
        self.all_buttons[key] = select_all_btn

        # Pills container (wrapping)
        pills_container = ctk.CTkFrame(section, fg_color="transparent")
        pills_container.pack(fill="x")

        # Create pills in a grid-like layout
        pills_frame = ctk.CTkFrame(pills_container, fg_color="transparent")
        pills_frame.pack(fill="x")

        row_frame = None
        pills_per_row = 0
        max_pills_per_row = 4

        for idx, option in enumerate(options):
            if pills_per_row == 0 or pills_per_row >= max_pills_per_row:
                row_frame = ctk.CTkFrame(pills_frame, fg_color="transparent")
                row_frame.pack(fill="x", pady=4)
                pills_per_row = 0

            pill_btn = self._create_pill_button(row_frame, option, key)
            pill_btn.pack(side="left", padx=6, pady=4)
            pills_per_row += 1

    def _create_pill_button(self, parent, option, key):
        """Créer un bouton pill individuel."""
        
        is_selected = option in self.filters.get(key, [])
        
        btn = ctk.CTkButton(
            parent,
            text=option,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold" if is_selected else "bold"),
            fg_color=self.THEME["pill_selected_bg"] if is_selected else self.THEME["pill_unselected"],
            hover_color="#DBEAFE" if is_selected else "#F3F4F6",
            text_color=self.THEME["primary"] if is_selected else self.THEME["text_gray"],
            corner_radius=20,
            height=38,
            border_width=2,
            border_color=self.THEME["pill_selected_border"] if is_selected else self.THEME["border"],
            command=lambda: self._toggle_pill(key, option, btn)
        )
        
        # Store reference
        if not hasattr(self, '_pill_buttons'):
            self._pill_buttons = {}
        if key not in self._pill_buttons:
            self._pill_buttons[key] = {}
        self._pill_buttons[key][option] = btn
        
        return btn

    def _toggle_pill(self, key, option, btn):
        """Toggle pill selection avec animation fluide."""
        
        if option in self.filters[key]:
            # Déselectionner avec transition
            self.filters[key].remove(option)
            self._animate_pill_deselect(btn)
        else:
            # Sélectionner avec transition
            self.filters[key].append(option)
            self._animate_pill_select(btn)
        
        # Mettre à jour le bouton All
        self._update_all_button(key)
        
        logger.info(f"Filter updated - {key}: {self.filters[key]}")

    def _clear_section(self, key):
        """Effacer toutes les sélections d'une section."""
        
        self.filters[key] = []
        
        # Désélectionner visuellement tous les pills de cette section
        if hasattr(self, '_pill_buttons') and key in self._pill_buttons:
            for option, btn in self._pill_buttons[key].items():
                self._animate_pill_deselect(btn)
        
        # Mettre à jour le bouton All
        self._update_all_button(key)
        
        logger.info(f"Section cleared - {key}")

    def _toggle_all(self, key):
        """Toggle toutes les options d'une section."""
        
        all_options = self.filter_options[key]
        
        # Si toutes les options sont sélectionnées, tout désélectionner
        if len(self.filters[key]) == len(all_options):
            self.filters[key] = []
            # Désélectionner visuellement tous les pills
            if hasattr(self, '_pill_buttons') and key in self._pill_buttons:
                for option, btn in self._pill_buttons[key].items():
                    self._animate_pill_deselect(btn)
        else:
            # Sinon, tout sélectionner
            self.filters[key] = all_options.copy()
            # Sélectionner visuellement tous les pills
            if hasattr(self, '_pill_buttons') and key in self._pill_buttons:
                for option, btn in self._pill_buttons[key].items():
                    self._animate_pill_select(btn)
        
        # Mettre à jour le bouton All
        self._update_all_button(key)
        
        logger.info(f"All toggled - {key}: {self.filters[key]}")

    def _update_all_button(self, key):
        """Mettre à jour l'état visuel du bouton Select All (optionnel maintenant)."""
        # Cette méthode n'est plus nécessaire car Select All est maintenant un simple label
        # mais on la garde pour compatibilité
        pass

    def _animate_pill_select(self, btn):
        """Animation de sélection du pill."""
        # Étape 1: Scale down
        btn.configure(
            fg_color="#DBEAFE",
            border_color=self.THEME["pill_selected_border"]
        )
        self.after(50, lambda: self._animate_pill_select_step2(btn))
    
    def _animate_pill_select_step2(self, btn):
        """Étape 2 de l'animation de sélection."""
        btn.configure(
            fg_color=self.THEME["pill_selected_bg"],
            text_color=self.THEME["primary"],
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        )
    
    def _animate_pill_deselect(self, btn):
        """Animation de désélection du pill."""
        # Étape 1: Fade
        btn.configure(
            fg_color="#F3F4F6",
            border_color="#D1D5DB"
        )
        self.after(50, lambda: self._animate_pill_deselect_step2(btn))
    
    def _animate_pill_deselect_step2(self, btn):
        """Étape 2 de l'animation de désélection."""
        btn.configure(
            fg_color=self.THEME["pill_unselected"],
            text_color=self.THEME["text_gray"],
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            border_color=self.THEME["border"]
        )

    def _discard(self):
        """Fermer la fenêtre sans appliquer les filtres."""
        logger.info("Filters discarded")
        self.destroy()

    def _reset_filters(self):
        """Réinitialiser tous les filtres."""
        
        for key in self.filters:
            self.filters[key] = []
        
        # Reset all pill buttons
        if hasattr(self, '_pill_buttons'):
            for key in self._pill_buttons:
                for option, btn in self._pill_buttons[key].items():
                    btn.configure(
                        fg_color=self.THEME["pill_unselected"],
                        hover_color="#F3F4F6",
                        text_color=self.THEME["text_gray"],
                        border_width=2,
                        border_color=self.THEME["border"],
                        font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
                    )
        
        # Reset all "Select All" circles
        for key in self.all_buttons:
            self._update_all_button(key)
        
        logger.info("All filters reset")

    def _apply_filters(self):
        """Appliquer les filtres sélectionnés."""
        
        logger.info(f"Filters applied: {self.filters}")
        if callable(self.on_apply):
            self.on_apply(self.filters)
        self.destroy()

    def _load_icon_image(self, base_name, size=(84, 84)):
        """Charger une icône depuis le répertoire des icônes."""
        if not base_name or not os.path.exists(self.icons_dir):
            logger.debug(f"Icons directory not found: {self.icons_dir}")
            return None

        candidates = [
            f"{base_name}.png",
            f"{base_name}.jpg",
            f"{base_name}.jpeg",
            f"{base_name}.svg",
            f"{base_name}_icon.png",
            f"{base_name}-icon.png",
            base_name.replace(" ", "_") + ".png",
            base_name.replace("-", "_") + ".png",
        ]

        for filename in candidates:
            path = os.path.join(self.icons_dir, filename)
            
            if os.path.exists(path):
                try:
                    img = Image.open(path).convert("RGBA")
                    img = img.resize(size, Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, size=size)
                    logger.info(f"Successfully loaded icon: {filename}")
                    return ctk_img
                except Exception as e:
                    logger.warning(f"Failed to load/resize {filename}: {e}")
                    return None

        logger.warning(f"Icon not found for: {base_name}")
        return None

    def _create_filter_square_icon(self, size=(26, 26)):
        """Créer l'icône de filtre par défaut."""
        w, h = size
        img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        # Dessiner un entonnoir blanc
        funnel = [(w * 0.33, h * 0.30), (w * 0.67, h * 0.30), (w * 0.55, h * 0.55), (w * 0.45, h * 0.55)]
        draw.polygon(funnel, fill=(255, 255, 255, 255))
        draw.rectangle([(w * 0.45, h * 0.55), (w * 0.55, h * 0.67)], fill=(255, 255, 255, 255))
        
        ctk_img = ctk.CTkImage(light_image=img, size=size)
        return ctk_img


# Exemple d'utilisation directe dans votre inventory_view
def main():
    """Exemple d'intégration dans votre programme inventory_view"""
    
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Inventory View - Filter Integration")
    root.geometry("1200x800")

    def handle_filters(filters):
        """Fonction callback pour gérer les filtres appliqués"""
        print("\n=== Filtres appliqués ===")
        for key, values in filters.items():
            if values:
                print(f"{key}: {', '.join(values)}")
    
    # Ouvrir directement la fenêtre de filtres au démarrage
    # Dans votre inventory_view, vous appellerez cela depuis votre bouton "Filter Engine"
    filter_window = FilterWindow(root, on_apply=handle_filters)

    root.mainloop()


if __name__ == "__main__":
    main()