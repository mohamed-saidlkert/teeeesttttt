import os
import logging
import customtkinter as ctk
from PIL import Image
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Shared icons directory
ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


class RoomDetailsPopup(ctk.CTkToplevel):
    """Fenêtre popup pour afficher les détails d'une zone"""
    
    THEME = {
        "bg": "#F0F4F9",
        "primary": "#166FFF",
        "text_dark": "#1E293B",
        "text_gray": "#9CA3AF",
        "text_medium": "#6B7280",
        "white": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "blue": "#4B9EFF",
        "green": "#16A34A",
        "red": "#DF3D3D",
        "orange": "#F59E0B",
        "light_blue": "#E0F2FE",
        "light_green": "#DCFDEC",
        "light_red": "#FDECEC",
        "light_orange": "#FEF3C7",
    }

    def __init__(self, parent, room_name: str, equipment: List[Dict], max_capacity: Optional[int] = None, icon_name: str = None):
        """
        Initialiser la popup de détails
        
        Args:
            parent: Fenêtre parente
            room_name: Nom de la zone
            equipment: Liste des équipements avec leurs détails
            max_capacity: Capacité maximale de la zone
            icon_name: Nom de l'icône à afficher
        """
        super().__init__(parent)
        
        self.room_name = room_name
        self.equipment = equipment
        self.max_capacity = max_capacity
        self.icon_name = icon_name
        self.total_items = len(equipment)
        self._icon_cache = {}
        
        # Configuration de la fenêtre
        self.title(f"{room_name} - Equipment Details")
        self.geometry("550x650")
        self.configure(fg_color=self.THEME["bg"])
        
        # Centrer la fenêtre
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (550 // 2)
        y = (self.winfo_screenheight() // 2) - (650 // 2)
        self.geometry(f"550x650+{x}+{y}")
        
        # Rendre la fenêtre modale
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()

    def _create_ui(self):
        """Créer l'interface de la popup"""
        # Container principal
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header avec icône et titre
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent", corner_radius=15)
        header_frame.pack(fill="x", pady=(0, 20))
        
        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(fill="x", padx=0, pady=15)
        
        # Icône de la pièce
        icon_frame = ctk.CTkFrame(
            header_content, 
            fg_color=self.THEME["primary"],
            corner_radius=12,
            width=50,
            height=50
        )
        icon_frame.pack(side="left", padx=(0, 15))
        icon_frame.pack_propagate(False)
        
        # Charger l'icône
        if self.icon_name:
            # Utiliser la version blanche de l'icône pour certaines zones
            if self.icon_name in ["zap", "lock", "package", "crown", "command", "bell", "building"]:
                icon_img = self._load_icon_image(f"{self.icon_name}_white", size=(28, 28))
            else:
                icon_img = self._load_icon_image(f"{self.icon_name}", size=(28, 28))
            
            if icon_img:
                icon_label = ctk.CTkLabel(
                    icon_frame,
                    image=icon_img,
                    text="",
                    fg_color="transparent"
                )
                icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Titre
        title_label = ctk.CTkLabel(
            header_content,
            text=self.room_name,
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title_label.pack(side="left", fill="x", expand=True)
        
        # Stats cards
        stats_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_rowconfigure(0, weight=1, minsize=70)
        
        # Card: Equipment Count
        count_card = ctk.CTkFrame(
            stats_frame, 
            fg_color=self.THEME["light_blue"],
            corner_radius=20,
            border_width=1.5,
            border_color="#BAE6FD"
        )
        count_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        count_content = ctk.CTkFrame(count_card, fg_color="transparent")
        count_content.pack(fill="both", expand=True, padx=20, pady=12)
        
        ctk.CTkLabel(
            count_content,
            text="EQUIPMENT COUNT",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["blue"],
            anchor="w"
        ).pack(anchor="w")
        
        count_number_frame = ctk.CTkFrame(count_content, fg_color="transparent")
        count_number_frame.pack(anchor="w", pady=(5, 0))
        
        ctk.CTkLabel(
            count_number_frame,
            text=str(self.total_items),
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=self.THEME["text_dark"]
        ).pack(side="left", pady=(0, 10))
        
        ctk.CTkLabel(
            count_number_frame,
            text=" UNITS",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="normal"),
            text_color=self.THEME["text_gray"]
        ).pack(side="left", anchor="s", pady=(0, 10))
        
        # Card: Occupancy
        occupancy_card = ctk.CTkFrame(
            stats_frame,
            fg_color=self._get_occupancy_color(),
            corner_radius=20,
            border_width=1.5,
            border_color=self._get_occupancy_border_color()
        )
        occupancy_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        occupancy_content = ctk.CTkFrame(occupancy_card, fg_color="transparent")
        occupancy_content.pack(fill="both", expand=True, padx=20, pady=12)
        
        ctk.CTkLabel(
            occupancy_content,
            text="OCCUPANCY",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self._get_occupancy_text_color(),
            anchor="w"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            occupancy_content,
            text=self._get_occupancy_status(),
            font=ctk.CTkFont(family="Segoe UI", size=21, weight="bold", slant="italic"),
            text_color=self._get_occupancy_text_color(),
            anchor="w"
        ).pack(anchor="w", pady=(10, 0))
        
        # Section: Equipment List Header
        manifest_header = ctk.CTkFrame(main_frame, fg_color="transparent")
        manifest_header.pack(fill="x", pady=(0, 15))

        hamburger_img = self._load_icon_image("menu", size=(18, 18))
        if hamburger_img:
            hamburger_label = ctk.CTkLabel(
                manifest_header,
                image=hamburger_img,
                text="",
                fg_color="transparent"
            )
            hamburger_label.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            manifest_header,
            text="EQUIPMENT INVENTORY",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_gray"],
            anchor="w"
        ).pack(side="left")

        # Container BLANC pour le scrollable frame
        equipment_container = ctk.CTkFrame(
            main_frame,
            fg_color=self.THEME["white"],
            corner_radius=20,
            border_width=1.5,
            border_color="#E5E7EB"
        )
        equipment_container.pack(fill="both", expand=True)

        # Scrollable frame SANS bordure (car le container parent a déjà la bordure)
        equipment_frame = ctk.CTkScrollableFrame(
            equipment_container,
            fg_color="transparent",  # ← Transparent maintenant
            corner_radius=0,         # ← Pas de coins arrondis
            border_width=0,          # ← Pas de bordure
            scrollbar_fg_color=self.THEME["white"],
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color=self.THEME["text_gray"]
        )
        equipment_frame.pack(fill="both", expand=True, padx=8, pady=15)  # ← Padding interne

        if self.equipment:
            for item in self.equipment:
                self._create_equipment_card(equipment_frame, item)
        else:
            empty_label = ctk.CTkLabel(
                equipment_frame,
                text="No equipment in this location",
                font=ctk.CTkFont(family="Segoe UI", size=14),
                text_color=self.THEME["text_gray"]
            )
            empty_label.pack(pady=40)

    def _create_equipment_card(self, parent, item: Dict):
        """Créer une carte pour un équipement"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["bg"],
            corner_radius=17,
            border_width=1.5,
            border_color="#E5E7EB"
        )
        card.pack(fill="x", padx=15, pady=(15,0))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=12, pady=12)
        
        # Icône de l'équipement
        icon_frame = ctk.CTkFrame(
            content,
            fg_color="#F9FAFB",
            corner_radius=10,
            width=40,
            height=40
        )
        icon_frame.pack(side="left", padx=(5, 12))
        icon_frame.pack_propagate(False)
        
        # Charger l'icône de l'équipement
        equipment_icon = self._load_icon_image(item.get('icon', 'monitor'), size=(20, 20))
        if equipment_icon:
            icon_label = ctk.CTkLabel(
                icon_frame,
                image=equipment_icon,
                text="",
                fg_color="transparent"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Informations de l'équipement
        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)
        
        # Nom de l'équipement
        name_label = ctk.CTkLabel(
            info_frame,
            text=item.get('name', 'Unknown Equipment').upper(),
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        # ID et Serial
        detail_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        detail_frame.pack(anchor="w", pady=(0, 0))
        
        id_label = ctk.CTkLabel(
            detail_frame,
            text=f"{item.get('id', 'N/A')}",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["primary"],
            anchor="w"
        )
        id_label.pack(side="left", padx=(0, 10))
        
        serial_label = ctk.CTkLabel(
            detail_frame,
            text=f"{item.get('serial', 'N/A')}",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="normal"),
            text_color=self.THEME["text_gray"],
            anchor="w"
        )
        serial_label.pack(side="left")
        
        # Status badge
        status_text = item.get('status', '').upper()
        text_color, border_color, bg_color = self._status_colors(status_text)
        
        status_badge = ctk.CTkFrame(
            content,
            fg_color=bg_color,
            border_color=border_color,
            border_width=1.5,
            corner_radius=10,
            height=31,
            width=110
        )
        status_badge.pack(side="right", padx=(12, 0))
        status_badge.pack_propagate(False)
        
        status_label = ctk.CTkLabel(
            status_badge,
            text=status_text,
            text_color=text_color,
            font=ctk.CTkFont(family="Tahoma", size=10, weight="bold"),
            fg_color="transparent"
        )
        status_label.pack(expand=True, padx=0)

    def _status_colors(self, status_text):
        """Retourner les couleurs pour le badge de statut"""
        if "ACTIVE" in status_text:
            return ("#1CBD87", "#C6EFE0", "#F0FBF7")
        elif "MAINTENANCE" in status_text:
            return ("#F59E0B", "#FCE8C5", "#FEF9F0")
        elif "AVAILABLE" in status_text:
            return ("#3B82F6", "#CEDEFB", "#F0F4FC")
        elif "RETIRED" in status_text:
            return ("#EF4444", "#FBD2D2", "#FEF3F3")
        else:
            return (self.THEME["text_medium"], "#E5E7EB", "#F3F4F6")

    def _get_occupancy_status(self) -> str:
        """Déterminer le statut d'occupation"""
        # Si aucun équipement, retourner NONE
        if self.total_items == 0:
            return "NONE"
        
        if self.max_capacity is None:
            return "NORMAL"
        
        usage_percent = (self.total_items / self.max_capacity) * 100
        
        if usage_percent >= 100:
            return "CRITICAL"
        elif usage_percent >= 90:
            return "HIGH"
        elif usage_percent >= 70:
            return "MEDIUM"
        else:
            return "NORMAL"

    def _get_occupancy_color(self) -> str:
        """Couleur de fond selon l'occupation"""
        status = self._get_occupancy_status()
        colors = {
            "NONE": "#F3F4F6",  # Gris clair pour NONE
            "NORMAL": self.THEME["light_green"],
            "MEDIUM": self.THEME["light_orange"],
            "HIGH": self.THEME["light_orange"],
            "CRITICAL": self.THEME["light_red"]
        }
        return colors.get(status, self.THEME["light_green"])

    def _get_occupancy_border_color(self) -> str:
        """Couleur de bordure selon l'occupation"""
        status = self._get_occupancy_status()
        colors = {
            "NONE": "#D1D5DB",  # Gris pour NONE
            "NORMAL": "#86EFAC",
            "MEDIUM": "#FCD34D",
            "HIGH": "#FCD34D",
            "CRITICAL": "#FCA5A5"
        }
        return colors.get(status, "#86EFAC")

    def _get_occupancy_text_color(self) -> str:
        """Couleur du texte selon l'occupation"""
        status = self._get_occupancy_status()
        colors = {
            "NONE": self.THEME["text_gray"],  # Gris pour NONE
            "NORMAL": self.THEME["green"],
            "MEDIUM": self.THEME["orange"],
            "HIGH": self.THEME["orange"],
            "CRITICAL": self.THEME["red"]
        }
        return colors.get(status, self.THEME["green"])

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


class FacilityMapView(ctk.CTkFrame):
    """Vue de la carte des installations avec zones et équipements"""
    
    ICONS_DIR = ICONS_DIR

    THEME = {
        "bg": "#F0F4F9",
        "primary": "#166FFF",
        "text_dark": "#1E293B",
        "text_gray": "#9CA3AF",
        "text_medium": "#6B7280",
        "white": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "blue": "#4B9EFF",
        "green": "#10B981",
        "red": "#EF4444",
        "orange": "#F59E0B",
        "light_blue": "#E0F2FE",
        "light_green": "#DCFDEC",
        "light_red": "#FDECEC",
        "light_orange": "#FEF3C7",
        "zone_green": "#DCFBEB",
        "zone_red": "#FDECEC",
        "zone_gray": "#F3F4F6"
    }

    def __init__(self, parent, inventory_data=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(fg_color=self.THEME["bg"], corner_radius=0)
        self.pack(fill="both", expand=True)
        self._icon_cache = {}

        # Utiliser les données d'inventaire fournies ou des données par défaut
        self.inventory_data = inventory_data or [
            {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001239-X", "id": "#ID213F0G", "brand": "MICROSOFT", "category": "PC", "location": "SECTION A", "status": "•  ACTIVE"},
            {"icon": "printer", "name": "HP LASERJET PRO", "serial": "SN-9928-HP", "id": "#PRT9928", "brand": "HP", "category": "PRINTER", "location": "RECEPTION", "status": "•  AVAILABLE"},
            {"icon": "server", "name": "DELL POWEREDGE", "serial": "SN-DL-102", "id": "#SRV102", "brand": "DELL", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  MAINTENANCE"},
            {"icon": "smartphone", "name": "IPHONE 13 PRO", "serial": "SN-APL-456", "id": "#PHN456", "brand": "APPLE", "category": "PHONE", "location": "CEO BUREAU", "status": "•  ACTIVE"},
            {"icon": "monitor", "name": "LENOVO THINKPAD", "serial": "SN-LEN-789", "id": "#LTP789", "brand": "LENOVO", "category": "PC", "location": "OFFICE 101", "status": "•  RETIRED"},
            {"icon": "monitor", "name": "MACBOOK PRO", "serial": "SN-APL-991", "id": "#MBP991", "brand": "APPLE", "category": "PC", "location": "BOSS BUREAU", "status": "•  ACTIVE"},
            {"icon": "printer", "name": "CANON PIXMA", "serial": "SN-CAN-556", "id": "#PRT556", "brand": "CANON", "category": "PRINTER", "location": "SECTION B", "status": "•  AVAILABLE"},
            {"icon": "server", "name": "HP PROLIANT", "serial": "SN-HP-887", "id": "#SRV887", "brand": "HP", "category": "STORAGE", "location": "UNDERGROUND", "status": "•  ACTIVE"},
            {"icon": "smartphone", "name": "SAMSUNG GALAXY", "serial": "SN-SAM-334", "id": "#PHN334", "brand": "SAMSUNG", "category": "PHONE", "location": "SECTION C", "status": "•  AVAILABLE"},
            {"icon": "monitor", "name": "DELL LATITUDE", "serial": "SN-DL-665", "id": "#LTP665", "brand": "DELL", "category": "PC", "location": "SECRET ROOM", "status": "•  MAINTENANCE"},
        ]

        # Organiser les données par localisation
        self._organize_facility_data()
        self._create_ui()

    def _organize_facility_data(self):
        """Organiser les données de l'inventaire par localisation"""
        # Grouper par localisation
        locations = {}
        for item in self.inventory_data:
            location = item.get('location', 'UNASSIGNED')
            if location not in locations:
                locations[location] = []
            locations[location].append(item)
        
        # Définir les zones exactes selon l'image avec leur configuration
        # Format: (nom, icône, max_capacité, type_zone)
        zone_definitions = [
            ("BOSS BUREAU", "crown", 2, "office"),           # Capacité: 2
            ("CEO BUREAU", "command", 2, "office"),          # Capacité: 2
            ("SECTION A", "package", 70, "section"),         # Capacité: 70
            ("MAIN STORAGE", "package", 4, "storage"),       # Capacité: 4 (sera rouge car 5 items)
            ("RECEPTION", "bell", 3, "office"),              # Capacité: 3
            ("OFFICE 101", "building", 5, "office"),         # Capacité: 5
            ("SECTION B", "package", 50, "section"),         # Capacité: 50
            ("SECTION C", "package", 30, "section"),         # Capacité: 30
            ("SECRET ROOM", "lock", 1, "restricted"),        # Capacité: 1
            ("UNDERGROUND", "zap", 10, "underground"),       # Capacité: 10
        ]
        
        # Créer la structure de données pour la carte
        # Format: (nom, equipment_list, max_capacité, type_zone, icône)
        self.facility_data = []
        
        for zone_name, icon, max_capacity, zone_type in zone_definitions:
            equipment = locations.get(zone_name, [])
            self.facility_data.append((zone_name, equipment, max_capacity, zone_type, icon))

    def _create_ui(self):
        """Créer l'interface utilisateur"""
        # Container principal
        main_padding_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_padding_frame.pack(fill="both", expand=True, padx=40, pady=40)

        # Titre en haut
        title_frame = ctk.CTkFrame(main_padding_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 20))

        title = ctk.CTkLabel(
            title_frame,
            text="FACILITY",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(side="left")

        title_blue = ctk.CTkLabel(
            title_frame,
            text=" MAP",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=self.THEME["primary"],
            anchor="w"
        )
        title_blue.pack(side="left")

        # Stats summary
        stats_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
        stats_frame.pack(side="right")
        
        total_equipment = len(self.inventory_data)
        total_locations = len(self.facility_data)
        
        stats_label = ctk.CTkLabel(
            stats_frame,
            text=f"{total_equipment} Equipment  •  {total_locations} Locations",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_gray"]
        )
        stats_label.pack()

        # Container principal BLANC
        main_container = ctk.CTkFrame(
            main_padding_frame, 
            fg_color=self.THEME["white"],
            corner_radius=35,
            border_width=2,
            border_color="#E5E7EB"
        )
        main_container.pack(fill="both", expand=True)

        # Container pour la grille
        grid_container = ctk.CTkFrame(main_container, fg_color="transparent")
        grid_container.pack(fill="both", expand=True, padx=30, pady=30)

        # Configuration de la grille (4 colonnes)
        for i in range(4):
            grid_container.grid_columnconfigure(i, weight=1, uniform="zone")
        
        for i in range(4):
            grid_container.grid_rowconfigure(i, weight=1, uniform="row")

        # Placer les zones sur la grille
        positions = [
            # Row 0
            (0, 0, 1, 1), (0, 1, 1, 1), (0, 2, 1, 1), (0, 3, 3, 1),
            # Row 1-2
            (1, 0, 2, 1), (1, 1, 2, 1), (1, 2, 1, 1),
            # Row 2
            (2, 2, 1, 1),
            # Row 3
            (3, 0, 1, 1), (3, 1, 1, 3),
        ]

        for i, (row, col, rowspan, colspan) in enumerate(positions):
            if i < len(self.facility_data):
                zone_data = self.facility_data[i]
                card = self._create_zone_card(grid_container, *zone_data)
                
                # Calculer les paddings
                pad_right = 10 if col < 3 else 0
                pad_bottom = 10 if row < 3 else 0
                
                card.grid(
                    row=row, 
                    column=col, 
                    rowspan=rowspan,
                    columnspan=colspan,
                    sticky="nsew", 
                    padx=(0, pad_right), 
                    pady=(0, pad_bottom)
                )

    def _create_zone_card(self, parent, name, equipment_list, max_capacity, zone_type, icon_name):
        """Créer une carte de zone"""
        items_count = len(equipment_list)
        
        # Déterminer les couleurs selon les nouvelles conditions
        # 1. Si vide (0 items) -> GRIS
        # 2. Si a des items mais pas plein -> VERT
        # 3. Si plein (items >= max_capacity) -> ROUGE
        
        if items_count == 0:
            # Zone vide -> GRIS
            bg_color = self.THEME["zone_gray"]
            hover_color = "#F9FAFB"
            border_color = "#D1D5DB"
        elif max_capacity is not None and items_count >= max_capacity:
            # Zone pleine ou dépassée -> ROUGE
            bg_color = self.THEME["zone_red"]
            hover_color = "#FEF2F2"
            border_color = "#FCA5A5"
        else:
            # Zone avec équipements mais pas pleine -> VERT
            bg_color = self.THEME["zone_green"]
            hover_color = "#ECFDF5"
            border_color = "#86EFAC"

        card = ctk.CTkFrame(
            parent,
            fg_color=bg_color,
            corner_radius=20,
            border_width=1.5,
            border_color=border_color,
            cursor="hand2"
        )

        card._original_color = bg_color
        card._hover_color = hover_color

        def on_enter(event):
            card.configure(fg_color=card._hover_color)
        
        def on_leave(event):
            card.configure(fg_color=card._original_color)
        
        def on_click(event):
            logger.info(f"Zone clicked: {name}")
            RoomDetailsPopup(self.winfo_toplevel(), name, equipment_list, max_capacity, icon_name)

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        card.bind("<Button-1>", on_click)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=10, pady=10)
        
        center_container = ctk.CTkFrame(content, fg_color="transparent")
        center_container.place(relx=0.5, rely=0.5, anchor="center")

        content.bind("<Enter>", on_enter)
        content.bind("<Leave>", on_leave)
        content.bind("<Button-1>", on_click)
        center_container.bind("<Enter>", on_enter)
        center_container.bind("<Leave>", on_leave)
        center_container.bind("<Button-1>", on_click)

        # Icône
        icon_img = self._load_icon_image(icon_name, size=(32, 32))
        if icon_img:
            icon_label = ctk.CTkLabel(
                center_container,
                image=icon_img,
                text="",
                fg_color="transparent"
            )
            icon_label.pack(anchor="center", pady=(0, 10))
            icon_label.bind("<Enter>", on_enter)
            icon_label.bind("<Leave>", on_leave)
            icon_label.bind("<Button-1>", on_click)

        # Container pour le nom
        name_container = ctk.CTkFrame(
            center_container,
            fg_color=self.THEME["white"],
            corner_radius=12,

        )
        name_container.pack(anchor="center", pady=(0, 8))
        name_container.bind("<Enter>", on_enter)
        name_container.bind("<Leave>", on_leave)
        name_container.bind("<Button-1>", on_click)

        name_label = ctk.CTkLabel(
            name_container,
            text=name,
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["text_medium"],
            anchor="center"
        )
        name_label.pack(anchor="center", padx=10, pady=0)
        name_label.bind("<Enter>", on_enter)
        name_label.bind("<Leave>", on_leave)
        name_label.bind("<Button-1>", on_click)

        # Compteur d'équipements
        if items_count > 0:
            capacity_text = f"({items_count})"
            capacity_label = ctk.CTkLabel(
                center_container,
                text=capacity_text,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_medium"],
                anchor="center"
            )
            capacity_label.pack(anchor="center")
            capacity_label.bind("<Enter>", on_enter)
            capacity_label.bind("<Leave>", on_leave)
            capacity_label.bind("<Button-1>", on_click)

        return card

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
            p = os.path.join(self.ICONS_DIR, name)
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

    def update_inventory_data(self, new_inventory_data):
        """
        Mettre à jour les données d'inventaire et recréer la carte
        
        Args:
            new_inventory_data: Liste des équipements de l'inventaire
        """
        self.inventory_data = new_inventory_data
        self._organize_facility_data()
        
        # Recréer l'interface
        for widget in self.winfo_children():
            widget.destroy()
        self._create_ui()


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Facility Map - Equipment Tracking")
    root.geometry("1400x900")

    # Données d'exemple - MAIN STORAGE sera CRITICAL/PLEIN (5 items > 4 max capacity)
    sample_inventory = [
        {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001239-X", "id": "#ID213F0G", "brand": "MICROSOFT", "category": "PC", "location": "SECTION A", "status": "•  ACTIVE"},
        {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001240-X", "id": "#ID213F1G", "brand": "MICROSOFT", "category": "PC", "location": "SECTION A", "status": "•  ACTIVE"},
        {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001241-X", "id": "#ID213F2G", "brand": "MICROSOFT", "category": "PC", "location": "SECTION A", "status": "•  ACTIVE"},
        {"icon": "printer", "name": "HP LASERJET PRO", "serial": "SN-9928-HP", "id": "#PRT9928", "brand": "HP", "category": "PRINTER", "location": "SECTION B", "status": "•  AVAILABLE"},
        {"icon": "printer", "name": "HP LASERJET PRO", "serial": "SN-9929-HP", "id": "#PRT9929", "brand": "HP", "category": "PRINTER", "location": "SECTION B", "status": "•  AVAILABLE"},
        # MAIN STORAGE: 5 items (> 4 max capacity) = CRITICAL/RED
        {"icon": "server", "name": "DELL POWEREDGE", "serial": "SN-DL-102", "id": "#SRV102", "brand": "DELL", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  MAINTENANCE"},
        {"icon": "server", "name": "HP PROLIANT", "serial": "SN-HP-103", "id": "#SRV103", "brand": "HP", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  ACTIVE"},
        {"icon": "server", "name": "DELL R740", "serial": "SN-DL-104", "id": "#SRV104", "brand": "DELL", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  ACTIVE"},
        {"icon": "server", "name": "HP DL380", "serial": "SN-HP-105", "id": "#SRV105", "brand": "HP", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  AVAILABLE"},
        {"icon": "server", "name": "CISCO UCS", "serial": "SN-CSC-106", "id": "#SRV106", "brand": "CISCO", "category": "STORAGE", "location": "MAIN STORAGE", "status": "•  ACTIVE"},
        {"icon": "smartphone", "name": "IPHONE 13 PRO", "serial": "SN-APL-456", "id": "#PHN456", "brand": "APPLE", "category": "PHONE", "location": "RECEPTION", "status": "•  ACTIVE"},
        {"icon": "monitor", "name": "LENOVO THINKPAD", "serial": "SN-LEN-789", "id": "#LTP789", "brand": "LENOVO", "category": "PC", "location": "OFFICE 101", "status": "•  RETIRED"},
        {"icon": "monitor", "name": "MACBOOK PRO", "serial": "SN-APL-991", "id": "#MBP991", "brand": "APPLE", "category": "PC", "location": "SECRET ROOM", "status": "•  ACTIVE"},
        {"icon": "server", "name": "HP PROLIANT", "serial": "SN-HP-887", "id": "#SRV887", "brand": "HP", "category": "STORAGE", "location": "UNDERGROUND", "status": "•  ACTIVE"},
        {"icon": "smartphone", "name": "SAMSUNG GALAXY", "serial": "SN-SAM-334", "id": "#PHN334", "brand": "SAMSUNG", "category": "PHONE", "location": "SECTION C", "status": "•  AVAILABLE"},
    ]

    view = FacilityMapView(root, inventory_data=sample_inventory)

    root.mainloop()