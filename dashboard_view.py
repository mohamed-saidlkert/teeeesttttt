import os
import logging
import customtkinter as ctk
from PIL import Image, ImageDraw
import math
from app.views.bar_chart import BarChart
from app.views.donut_chart import DonutChart

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Shared icons directory
ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


class DashboardView(ctk.CTkFrame):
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
        "light_green": "#D1FAE5",
        "light_red": "#FEE2E2",
        "light_orange": "#FEF3C7"
    }

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(fg_color=self.THEME["bg"], corner_radius=0)
        self.pack(fill="both", expand=True)
        self._icon_cache = {}

        # Créer un scrollable frame pour tout le contenu
        self.scroll_container = ctk.CTkScrollableFrame(
            self,
            fg_color=self.THEME["bg"],
            scrollbar_fg_color=self.THEME["bg"],
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color=self.THEME["text_gray"]
        )
        self.scroll_container.pack(fill="both", expand=True)

        # Données exemple
        self.stats = {
            "total_assets": 9,
            "active_units": 4,
            "warranty_alerts": 2,
            "retired_assets": 1
        }

        self.equipment_distribution = {
            "Computers": 2,
            "Routers": 1,
            "Screens": 5,
            "Accessories": 3,
            "Phones": 7,
            "Phnes": 9,
            "Phone": 3,
            "Servers": 4,
            "Printers": 6
        }

        self.status_breakdown = [
            ("ACTIVE", 10, "#10B981"),
            ("AVAILABLE", 7, "#3B82F6"),
            ("MAINTENANCE", 6, "#F59E0B"),
            ("RETIRED", 5, "#EF4444")
        ]

        self._create_ui()

    def _create_ui(self):
        # Titre
        title_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        title_frame.pack(fill="x", padx=40, pady=(24, 8))

        title = ctk.CTkLabel(
            title_frame,
            text="Dashboard Overview",
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            title_frame,
            text="EQUIPMENT STATUS",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["primary"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(0, 0), padx=(2,0))

        # Cartes de stats
        stats_container = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        stats_container.pack(fill="x", padx=40, pady=(20, 30))

        self._create_stat_card(
            stats_container,
            "TOTAL ASSETS",
            str(self.stats["total_assets"]),
            "cube",
            self.THEME["blue"],
            self.THEME["light_blue"]
        ).pack(side="left", padx=(0, 15), fill="both", expand=True)

        self._create_stat_card(
            stats_container,
            "ACTIVE UNITS",
            str(self.stats["active_units"]),
            "check-circle",
            self.THEME["green"],
            self.THEME["light_green"]
        ).pack(side="left", padx=(0, 15), fill="both", expand=True)

        self._create_stat_card(
            stats_container,
            "WARRANTY ALERTS",
            str(self.stats["warranty_alerts"]),
            "alert",
            self.THEME["red"],
            self.THEME["light_red"]
        ).pack(side="left", padx=(0, 15), fill="both", expand=True)

        self._create_stat_card(
            stats_container,
            "RETIRED ASSETS",
            str(self.stats["retired_assets"]),
            "trash-red",
            self.THEME["red"],
            self.THEME["light_red"]
        ).pack(side="left", fill="both", expand=True)

        # Container pour les graphiques
        charts_container = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        charts_container.pack(fill="both", expand=True, padx=40, pady=(0, 40))

        # Graphique Equipment Distribution (gauche, 60%)
        dist_card = ctk.CTkFrame(
            charts_container,
            fg_color=self.THEME["white"],
            corner_radius=35,
            width=700,
            height=450
        )
        dist_card.pack(side="left", fill="both", expand=True, padx=(0, 20))
        dist_card.pack_propagate(False)

        dist_title = ctk.CTkLabel(
            dist_card,
            text="EQUIPMENT DISTRIBUTION",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        dist_title.pack(anchor="w", padx=30, pady=(25, 20))

        # Utiliser la classe BarChart
        self.bar_chart = BarChart(dist_card, self.equipment_distribution)
        self.bar_chart.pack(fill="both", expand=True, padx=30, pady=(10, 30))

        # Graphique Status Breakdown (droite, 40%)
        status_card = ctk.CTkFrame(
            charts_container,
            fg_color=self.THEME["white"],
            corner_radius=35,
            width=450,
            height=450
        )
        status_card.pack(side="right", fill="both", padx=(0, 0))
        status_card.pack_propagate(False)

        status_title = ctk.CTkLabel(
            status_card,
            text="STATUS BREAKDOWN",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        status_title.pack(anchor="w", padx=30, pady=(25, 20))

        # Utiliser la classe DonutChart
        self.donut_chart = DonutChart(status_card, self.status_breakdown, center_text="GLOBAL ITEMS")
        self.donut_chart.pack(fill="both", expand=True, padx=30, pady=(10, 30))

        # Légende pour le donut chart
        self._create_donut_legend(status_card)

        # Container pour les 4 cartes supplémentaires
        bottom_cards_container = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        bottom_cards_container.pack(fill="x", padx=40, pady=(0, 40))

        # Battery Hub
        self._create_battery_hub(bottom_cards_container).pack(side="left", fill="both", expand=True, padx=(0, 15))

        # Repair Hub
        self._create_repair_hub(bottom_cards_container).pack(side="left", fill="both", expand=True, padx=(0, 15))

        # Critical Supplies (NOUVEAU)
        self._create_critical_supplies(bottom_cards_container).pack(side="left", fill="both", expand=True, padx=(0, 15))

        # Intelligence Feed
        self._create_intelligence_feed(bottom_cards_container).pack(side="left", fill="both", expand=True)

    def _create_donut_legend(self, parent):
        """Créer la légende pour le donut chart en grille 2x2"""
        # Container principal avec grid
        legend_frame = ctk.CTkFrame(parent, fg_color="transparent")
        legend_frame.pack(fill="x", padx=30, pady=(10, 30))

        # Configurer les colonnes pour qu'elles aient la même largeur
        legend_frame.grid_columnconfigure(0, weight=1, uniform="legend")
        legend_frame.grid_columnconfigure(1, weight=1, uniform="legend")

        # Créer les 4 items en grille
        # Ligne 0
        self._create_legend_item(legend_frame, *self.status_breakdown[0]).grid(
            row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 10)
        )
        self._create_legend_item(legend_frame, *self.status_breakdown[1]).grid(
            row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 10)
        )

        # Ligne 1
        self._create_legend_item(legend_frame, *self.status_breakdown[2]).grid(
            row=1, column=0, sticky="ew", padx=(0, 5)
        )
        self._create_legend_item(legend_frame, *self.status_breakdown[3]).grid(
            row=1, column=1, sticky="ew", padx=(5, 0)
        )

    def _create_legend_item(self, parent, label, value, color):
        """Créer un item de légende avec son propre container bordé"""
        # Container avec bordure (bordure plus visible)
        item = ctk.CTkFrame(
            parent,
            fg_color="#F9FAFB",          # Fond légèrement gris
            corner_radius=15,
        )
        
        # Contenu interne avec grid pour meilleur contrôle
        content = ctk.CTkFrame(item, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=5)
        
        # Configurer grid : colonne 0 pour le contenu gauche, colonne 1 pour la valeur droite
        content.grid_columnconfigure(0, weight=1)  # Colonne gauche prend tout l'espace
        content.grid_columnconfigure(1, weight=0)  # Colonne droite taille fixe
        
        # Frame gauche (point + label)
        left_frame = ctk.CTkFrame(content, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="w")
        
        # Point de couleur
        dot = ctk.CTkFrame(left_frame, width=8, height=8, corner_radius=5, fg_color=color)
        dot.pack(side="left", padx=(10, 8))
        dot.pack_propagate(False)
        
        # Label
        text = ctk.CTkLabel(
            left_frame, 
            text=label, 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["text_medium"], 
            anchor="w"
        )
        text.pack(side="left", padx=(0, 0))
        
        # Valeur (colonne droite, alignée à droite)
        val = ctk.CTkLabel(
            content, 
            text=str(value), 
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_medium"], 
            anchor="e"
        )
        val.grid(row=0, column=1, sticky="e", padx=(0, 10))
        
        return item

    def _create_stat_card(self, parent, label, value, icon_name, color, bg_color):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["white"],
            corner_radius=35,
            height=40
        )

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=(25,25), pady=10)

        # Texte à gauche
        text_frame = ctk.CTkFrame(content, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True)

        label_widget = ctk.CTkLabel(
            text_frame,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_gray"],
            anchor="w"
        )
        label_widget.pack(anchor="w", pady=(10,0))

        value_widget = ctk.CTkLabel(
            text_frame,
            text=value,
            font=ctk.CTkFont(family="Segoe UI", size=30, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        value_widget.pack(anchor="w", pady=(0,10))

        # Icône à droite
        icon_container = ctk.CTkFrame(
            content,
            width=56,
            height=56,
            corner_radius=20,
            fg_color=bg_color
        )
        icon_container.pack(side="right")
        icon_container.pack_propagate(False)

        icon_img = self._load_icon_image(icon_name, size=(28, 28))
        if icon_img:
            icon_label = ctk.CTkLabel(
                icon_container,
                image=icon_img,
                text="",
                fg_color=bg_color
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        return card

    def _create_battery_hub(self, parent):
        """Carte Battery Hub avec batteries dégradées"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["white"],
            corner_radius=35
        )

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="x", expand=True)

        title = ctk.CTkLabel(
            title_frame,
            text="BATTERY HUB",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w", pady=(0, 0))

        subtitle = ctk.CTkLabel(
            title_frame,
            text="DEGRADED CELLS (< 80%)",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self.THEME["orange"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(0, 0))

        # Icône batterie dans un container
        icon_container = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=12,
            fg_color="#FFF7ED"
        )
        icon_container.pack(side="right")
        icon_container.pack_propagate(False)
        
        battery_icon = self._load_icon_image("battery", size=(20, 20))
        if battery_icon:
            icon_label = ctk.CTkLabel(icon_container, image=battery_icon, text="")
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Liste des batteries
        batteries = [
            ("IPHONE 15 PRO", 75),
            ("SURFACE LAPTOP", 78)
        ]

        for device, percentage in batteries:
            battery_item = ctk.CTkFrame(card, fg_color="transparent")
            battery_item.pack(fill="x", padx=30, pady=(0, 15))

            # Device name et percentage
            info_row = ctk.CTkFrame(battery_item, fg_color="transparent")
            info_row.pack(fill="x", pady=(0, 5))

            # Frame gauche avec texte
            left_frame = ctk.CTkFrame(info_row, fg_color="transparent")
            left_frame.pack(side="left", fill="x", expand=True)

            device_label = ctk.CTkLabel(
                left_frame,
                text=device,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_dark"],
                anchor="w"
            )
            device_label.pack(side="left")

            percentage_label = ctk.CTkLabel(
                info_row,
                text=f"{percentage}%",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["red"],
                anchor="e"
            )
            percentage_label.pack(side="right")

            # Barre de progression
            progress_bg = ctk.CTkFrame(battery_item, fg_color="#F3F4F6", height=8, corner_radius=4)
            progress_bg.pack(fill="x")
            progress_bg.pack_propagate(False)

            progress_fill = ctk.CTkFrame(
                progress_bg,
                fg_color=self.THEME["red"],
                height=8,
                corner_radius=4
            )
            progress_fill.place(x=0, y=0, relwidth=percentage/100)

        # Alert box
        alert_box = ctk.CTkFrame(
            card,
            fg_color="#FEF2F2",
            corner_radius=12
        )
        alert_box.pack(fill="x", padx=30, pady=(10, 25))

        alert_content = ctk.CTkFrame(alert_box, fg_color="transparent")
        alert_content.pack(fill="x", padx=15, pady=15)

        # Icône zap-off dans l'alert box
        alert_header = ctk.CTkFrame(alert_content, fg_color="transparent")
        alert_header.pack(fill="x", pady=(0, 5))

        zap_icon = self._load_icon_image("zap-off", size=(16, 16))
        if zap_icon:
            icon_label = ctk.CTkLabel(alert_header, image=zap_icon, text="", fg_color="transparent")
            icon_label.pack(side="left", padx=(0, 8))

        alert_title = ctk.CTkLabel(
            alert_header,
            text="CRITICAL THRESHOLD: 60%",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["red"],
            anchor="w"
        )
        alert_title.pack(side="left")

        alert_text = ctk.CTkLabel(
            alert_content,
            text="Batteries below this level are unstable.\nDecommissioning is required to prevent terminal\nhardware failure.",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=self.THEME["text_medium"],
            anchor="w",
            justify="left"
        )
        alert_text.pack(anchor="w", pady=(0, 10))

        return card

    def _create_repair_hub(self, parent):
        """Carte Repair Hub avec unités en réparation"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["white"],
            corner_radius=35
        )

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="x", expand=True)

        title = ctk.CTkLabel(
            title_frame,
            text="REPAIR HUB",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w", pady=(0, 0))

        subtitle = ctk.CTkLabel(
            title_frame,
            text="CURRENT REPAIRS",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self.THEME["orange"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(0, 0))

        # Icône construction dans un container
        icon_container = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=12,
            fg_color="#FFFBEB"
        )
        icon_container.pack(side="right")
        icon_container.pack_propagate(False)
        
        repair_icon = self._load_icon_image("construction", size=(20, 20))
        if repair_icon:
            icon_label = ctk.CTkLabel(icon_container, image=repair_icon, text="")
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Grand texte 1 UNITS IN REPAIR
        units_frame = ctk.CTkFrame(card, fg_color="transparent")
        units_frame.pack(fill="x", padx=30, pady=(10, 20))

        units_label = ctk.CTkLabel(
            units_frame,
            text="1 UNITS IN REPAIR",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=self.THEME["orange"],
            anchor="w"
        )
        units_label.pack(anchor="w")

        # Section titre
        section_title = ctk.CTkLabel(
            card,
            text="UNITS IN REPAIR",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self.THEME["text_gray"],
            anchor="w"
        )
        section_title.pack(anchor="w", padx=30, pady=(0, 15))

        # Liste des réparations
        repairs = [
            ("DELL POWEREDGE", "#SRV102", "5 DAYS")
        ]

        for device, serial, eta in repairs:
            repair_item = ctk.CTkFrame(card, fg_color="transparent")
            repair_item.pack(fill="x", padx=30, pady=(0, 15))

            # Left: icône + info
            left_frame = ctk.CTkFrame(repair_item, fg_color="transparent")
            left_frame.pack(side="left", fill="x", expand=True)

            # Frame pour icône + device name
            device_row = ctk.CTkFrame(left_frame, fg_color="transparent")
            device_row.pack(anchor="w")

            # Icône activity-red pour chaque item
            item_icon = self._load_icon_image("activity-red", size=(16, 16))
            if item_icon:
                icon_label = ctk.CTkLabel(device_row, image=item_icon, text="", fg_color="transparent")
                icon_label.pack(side="left", padx=(0, 8))

            device_label = ctk.CTkLabel(
                device_row,
                text=device,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_dark"],
                anchor="w"
            )
            device_label.pack(side="left")

            serial_label = ctk.CTkLabel(
                left_frame,
                text=serial,
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="w"
            )
            serial_label.pack(anchor="w", pady=(2, 0))

            # Right: ETA avec icône
            right_frame = ctk.CTkFrame(repair_item, fg_color="transparent")
            right_frame.pack(side="right")

            eta_title = ctk.CTkLabel(
                right_frame,
                text="EST. RETURN",
                font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="e"
            )
            eta_title.pack(anchor="e")

            # Frame pour icône + ETA
            eta_row = ctk.CTkFrame(right_frame, fg_color="transparent")
            eta_row.pack(anchor="e", pady=(2, 0))

            # Icône clock
            clock_icon = self._load_icon_image("clock", size=(14, 14))
            if clock_icon:
                clock_label = ctk.CTkLabel(
                    eta_row,
                    image=clock_icon,
                    text="",
                    fg_color="transparent"
                )
                clock_label.pack(side="left", padx=(0, 6))

            eta_label = ctk.CTkLabel(
                eta_row,
                text=eta,
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                text_color=self.THEME["orange"],
                anchor="e"
            )
            eta_label.pack(side="left")

        # Bouton
        check_btn = ctk.CTkButton(
            card,
            text="CHECK ITEMS BEING FIXED  →",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["white"],
            fg_color="#111827",
            hover_color="#181F29",
            corner_radius=12,
            height=50,
            command=lambda: logger.info("Check repair items")
        )
        check_btn.pack(fill="x", padx=30, pady=(15, 30))

        return card

    def _create_critical_supplies(self, parent):
        """Carte Critical Supplies avec alertes de stock bas"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["white"],
            corner_radius=35
        )

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="x", expand=True)

        title = ctk.CTkLabel(
            title_frame,
            text="CRITICAL SUPPLIES",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w", pady=(0, 0))

        subtitle = ctk.CTkLabel(
            title_frame,
            text="LOW STOCK ALERT",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self.THEME["red"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(0, 0))

        # Icône triangle-alert dans un container
        icon_container = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=12,
            fg_color="#FEF2F2"
        )
        icon_container.pack(side="right")
        icon_container.pack_propagate(False)
        
        alert_icon = self._load_icon_image("triangle-alert", size=(20, 20))
        if alert_icon:
            icon_label = ctk.CTkLabel(icon_container, image=alert_icon, text="")
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Liste des items en stock bas
        supplies = [
            ("65W USB-C POWER ADAPTER", 4, 5),
            ("USB FLASH DRIVE 64GB", 13, 15)
        ]

        for item, available, limit in supplies:
            supply_box = ctk.CTkFrame(
                card,
                fg_color="#FEF2F2",
                corner_radius=17
            )
            supply_box.pack(fill="x", padx=30, pady=(0, 15))

            supply_content = ctk.CTkFrame(supply_box, fg_color="transparent")
            supply_content.pack(fill="x", padx=20, pady=(15, 15))

            # Top row: icône archive + item name + badge LOW
            top_row = ctk.CTkFrame(supply_content, fg_color="transparent")
            top_row.pack(fill="x", pady=(0, 10))

            # Left: icône + item name
            left_section = ctk.CTkFrame(top_row, fg_color="transparent")
            left_section.pack(side="left", fill="x", expand=True)

            # Icône archive
            archive_icon = self._load_icon_image("archive", size=(16, 16))
            if archive_icon:
                icon_label = ctk.CTkLabel(left_section, image=archive_icon, text="", fg_color="transparent")
                icon_label.pack(side="left", padx=(0, 8))

            item_label = ctk.CTkLabel(
                left_section,
                text=item,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_dark"],
                anchor="w"
            )
            item_label.pack(side="left")

            # Container pour badge LOW
            badge_container = ctk.CTkFrame(
                top_row,
                fg_color=self.THEME["red"],
                corner_radius=11
            )
            badge_container.pack(side="right")

            badge_label = ctk.CTkLabel(
                badge_container,
                text="LOW",
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.THEME["white"],
                anchor="center"
            )
            badge_label.pack(padx=12, pady=4)

            # Bottom row: AVAILABLE UNITS titre
            units_title = ctk.CTkLabel(
                supply_content,
                text="AVAILABLE UNITS",
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="w"
            )
            units_title.pack(anchor="w", pady=(0, 5))

            # Valeur (available / limit)
            value_frame = ctk.CTkFrame(supply_content, fg_color="transparent")
            value_frame.pack(anchor="w")

            available_label = ctk.CTkLabel(
                value_frame,
                text=str(available),
                font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
                text_color=self.THEME["red"],
                anchor="w"
            )
            available_label.pack(side="left")

            limit_label = ctk.CTkLabel(
                value_frame,
                text=f" / {limit} LIMIT",
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="w"
            )
            limit_label.pack(side="left")

        # Bouton VIEW MORE
        view_btn = ctk.CTkButton(
            card,
            text="VIEW MORE  →",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["white"],
            fg_color=self.THEME["red"],
            hover_color="#DC2626",
            corner_radius=12,
            height=50,
            command=lambda: logger.info("View more supplies")
        )
        view_btn.pack(fill="x", padx=30, pady=(10, 30))

        return card

    def _create_intelligence_feed(self, parent):
        """Carte Intelligence Feed avec violations de densité"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.THEME["white"],
            corner_radius=35
        )

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="x", expand=True)

        title = ctk.CTkLabel(
            title_frame,
            text="INTELLIGENCE FEED",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w",pady=(0, 0))

        subtitle = ctk.CTkLabel(
            title_frame,
            text="DENSITY VIOLATIONS",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self.THEME["red"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(0, 0))

        # Icône shield-x dans un container
        icon_container = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=12,
            fg_color="#FEF2F2"
        )
        icon_container.pack(side="right")
        icon_container.pack_propagate(False)
        
        shield_icon = self._load_icon_image("shield-x", size=(20, 20))
        if shield_icon:
            icon_label = ctk.CTkLabel(icon_container, image=shield_icon, text="")
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Violations
        violations = [
            ("MAIN STORAGE", "HIGH OCCUPANCY", 3, 2),
            ("SECTION A", "HIGH OCCUPANCY", 88, 70)
        ]

        for location, status, current, max_val in violations:
            violation_box = ctk.CTkFrame(
                card,
                fg_color="#FEF2F2",
                corner_radius=17
            )
            violation_box.pack(fill="x", padx=30, pady=(0, 20))

            violation_content = ctk.CTkFrame(violation_box, fg_color="transparent")
            violation_content.pack(fill="x", padx=20, pady=(5,20))

            # Top row: location + status avec icône map-pin
            top_row = ctk.CTkFrame(violation_content, fg_color="transparent")
            top_row.pack(fill="x", pady=(0, 0))

            # Left: icône + location
            left_section = ctk.CTkFrame(top_row, fg_color="transparent")
            left_section.pack(side="left", fill="x", expand=True)

            # Icône map-pin
            map_icon = self._load_icon_image("map-pin", size=(14, 14))
            if map_icon:
                icon_label = ctk.CTkLabel(left_section, image=map_icon, text="", fg_color="transparent")
                icon_label.pack(side="left", padx=(0, 8))

            location_label = ctk.CTkLabel(
                left_section,
                text=location,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_dark"],
                anchor="w"
            )
            location_label.pack(side="left")

            # Container pour HIGH OCCUPANCY
            status_container = ctk.CTkFrame(
                top_row,
                fg_color="#FFFFFF",
                corner_radius=11
            )
            status_container.pack(side="right")

            status_label = ctk.CTkLabel(
                status_container,
                text=status,
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.THEME["red"],
                anchor="center"
            )
            status_label.pack(padx=5, pady=0)

            # Bottom row: assets count + chevron
            bottom_row = ctk.CTkFrame(violation_content, fg_color="transparent")
            bottom_row.pack(fill="x")

            # Left: TOTAL ASSETS et valeur sur 2 lignes
            left_assets = ctk.CTkFrame(bottom_row, fg_color="transparent")
            left_assets.pack(side="left", fill="y")

            assets_title = ctk.CTkLabel(
                left_assets,
                text="TOTAL ASSETS",
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="w"
            )
            assets_title.pack(anchor="w")

            # Frame pour la valeur (current / max)
            value_frame = ctk.CTkFrame(left_assets, fg_color="transparent")
            value_frame.pack(anchor="w")

            assets_value = ctk.CTkLabel(
                value_frame,
                text=f"{current}",
                font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
                text_color=self.THEME["red"],
                anchor="w"
            )
            assets_value.pack(side="left")

            assets_max = ctk.CTkLabel(
                value_frame,
                text=f" / {max_val} MAX",
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=self.THEME["text_gray"],
                anchor="w"
            )
            assets_max.pack(side="left")

            # Right: icône chevron-left
            chevron_icon = self._load_icon_image("chevron-left", size=(24, 24))
            if chevron_icon:
                chevron_label = ctk.CTkLabel(
                    bottom_row,
                    image=chevron_icon,
                    text="",
                    fg_color="transparent"
                )
                chevron_label.pack(side="right")

        return card

    def _load_icon_image(self, base_name, size=(84, 84)):
        if not base_name:
            return None

        key = f"{base_name}_{size[0]}x{size[1]}"
        if key in self._icon_cache:
            return self._icon_cache[key]

        candidates = [
            f"{base_name}.png",
            f"{base_name}".replace(" ", "_") + ".png",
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
                    return ctk_img
                except Exception:
                    logger.exception("Error loading icon %s", p)
                    break

        self._icon_cache[key] = None
        return None


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Dashboard")
    root.geometry("1400x900")

    view = DashboardView(root)

    root.mainloop()