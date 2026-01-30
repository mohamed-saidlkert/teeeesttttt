import os
import logging
import customtkinter as ctk
from PIL import Image, ImageDraw
from datetime import datetime

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


class AddEquipmentWindow(ctk.CTkToplevel):
    """Fenêtre pour ajouter un nouvel équipement."""

    THEME = {
        "bg": "#F8F9FA",
        "card_bg": "#FFFFFF",
        "white": "#FFFFFF",
        "primary": "#4081F5",
        "primary_hover": "#5899FA",
        "text_dark": "#1E293B",
        "text_gray": "#9CA3AF",
        "text_medium": "#6B7280",
        "border": "#E5E7EB",
        "input_bg": "#F7F9FB",
        "label_text": "#A0AEC0",
        "close_hover": "#F3F4F6"
    }

    def __init__(self, parent, on_submit=None, icons_dir=None, **kwargs):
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

        self.on_submit = on_submit
        
        # Données du formulaire
        self.form_data = {
            "asset_model": "",
            "brand": "",
            "serial_number": "",
            "warranty_date": None,
            "category": "",
            "assigned_area": "",
            "status": ""
        }
        
        # Variables pour les champs
        self.entries = {}
        self.dropdowns = {}
        self.dropdown_frames = {}  # Pour stocker les frames des dropdowns

        self._create_ui()
        
        # Bind global click pour retirer le focus des champs
        self.bind("<Button-1>", self._handle_global_click)

    def _handle_global_click(self, event):
        """Gérer les clics globaux pour retirer le focus des champs"""
        # Obtenir le widget cliqué
        widget = event.widget
        
        # Vérifier si le clic est sur un Entry
        if isinstance(widget, ctk.CTkEntry):
            return  # Ne rien faire si on clique sur un champ de texte
        
        # Vérifier si le widget est un descendant d'un Entry
        parent = widget
        while parent:
            if isinstance(parent, ctk.CTkEntry):
                return  # Ne rien faire si on clique sur un élément d'un Entry
            try:
                parent = parent.master
            except:
                break
        
        # Si on arrive ici, le clic est en dehors des Entry
        # Retirer le focus de tous les entry fields
        self.focus_set()

    def _create_ui(self):
        # Configuration du fond de la fenêtre directement
        self.configure(fg_color=self.THEME["white"])

        # Header avec titre et bouton close
        header = ctk.CTkFrame(self, fg_color="transparent", height=60)
        header.pack(fill="x", padx=30, pady=(25, 15))
        header.pack_propagate(False)

        # Titre
        title_label = ctk.CTkLabel(
            header,
            text="REGISTER EQUIPMENT",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=self.THEME["text_dark"],
            anchor="w"
        )
        title_label.pack(side="left")

        # Separator
        separator = ctk.CTkFrame(self, fg_color=self.THEME["border"], height=1)
        separator.pack(fill="x", padx=30, pady=(0, 20))

        # Scrollable content
        content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_fg_color="transparent",
            scrollbar_button_color="#CBD5E1",
            scrollbar_button_hover_color="#B3BAC2"
        )
        content.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        # Créer les champs du formulaire en 2 colonnes
        # Row 1: Asset Model + Brand
        row1 = ctk.CTkFrame(content, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 20))
        
        self._create_input_field(
            row1, 
            "ASSET MODEL", 
            "asset_model", 
            placeholder="SURFACE PRO",
            side="left",
            width=310
        )
        
        self._create_input_field(
            row1, 
            "BRAND", 
            "brand", 
            placeholder="HP / DELL",
            side="right",
            width=310
        )

        # Row 2: Serial Number + Warranty Date
        row2 = ctk.CTkFrame(content, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 20))
        
        self._create_input_field(
            row2, 
            "SERIAL NUMBER", 
            "serial_number", 
            placeholder="MAX 9 CHARS",
            side="left",
            width=310
        )
        
        self._create_date_picker(row2, "WARRANTY EXP.", "warranty_date")

        # Row 3: Category + Assigned Area
        row3 = ctk.CTkFrame(content, fg_color="transparent")
        row3.pack(fill="x", pady=(0, 20))
        
        self._create_dropdown_field(
            row3,
            "CATEGORY",
            "category",
            options=["PC", "Printer", "Phone", "Storage", "Monitor", "Keyboard", "Server"],
            side="left",
            width=310
        )
        
        self._create_dropdown_field(
            row3,
            "ASSIGNED AREA",
            "assigned_area",
            options=["Office 105", "Office 201", "Office 302", "Reception", "IT Server Room", "Warehouse"],
            side="right",
            width=310
        )

        # Row 4: Status (full width)
        row4 = ctk.CTkFrame(content, fg_color="transparent")
        row4.pack(fill="x", pady=(0, 20))
        
        self._create_dropdown_field(
            row4,
            "STATUS",
            "status",
            options=["Active", "Available", "Maintenance", "Retired"],
            side="left",
            width=640
        )

        # Separator bottom
        separator_bottom = ctk.CTkFrame(self, fg_color=self.THEME["border"], height=1)
        separator_bottom.pack(fill="x", padx=30, pady=(0, 20))

        # Bottom buttons
        bottom = ctk.CTkFrame(self, fg_color="transparent", height=60)
        bottom.pack(fill="x", padx=30, pady=(0, 25))
        bottom.pack_propagate(False)

        # Bouton Discard (rouge avec style filter)
        discard_btn = ctk.CTkButton(
            bottom,
            text="DISCARD",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#FEF2F2",
            hover_color="#FEE5E5",
            text_color="#DD2A2A",
            border_width=1.5,
            border_color="#FEE5E5",
            corner_radius=16,
            width=140,
            height=54,
            command=self._discard
        )
        discard_btn.pack(side="left")

        # Bouton Reset (gris avec style filter)
        reset_btn = ctk.CTkButton(
            bottom,
            text="RESET",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#F7F9FB",
            hover_color="#EFEFF2",
            text_color="#6B7280",
            corner_radius=16,
            width=140,
            height=54,
            border_color=self.THEME["border"],
            border_width=1.5,
            command=self._reset
        )
        reset_btn.pack(side="left", padx=(10, 0))

        # Bouton Confirm Entry
        confirm_btn = ctk.CTkButton(
            bottom,
            text="CONFIRM ENTRY",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["primary"],
            hover_color=self.THEME["primary_hover"],
            text_color=self.THEME["white"],
            corner_radius=16,
            width=340,
            height=54,
            command=self._submit
        )
        confirm_btn.pack(side="right")

    def _create_input_field(self, parent, label, key, placeholder="", side="left", width=230):
        """Créer un champ de saisie texte avec focus/blur effects."""
        container = ctk.CTkFrame(parent, fg_color="transparent", width=width)
        if side == "left":
            container.pack(side="left", padx=(0, 15))
        else:
            container.pack(side="right")
        
        # Label
        label_widget = ctk.CTkLabel(
            container,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["label_text"],
            anchor="w"
        )
        label_widget.pack(anchor="w", pady=(0, 17), padx=(10,0))
        
        # Entry - bordure grise par défaut
        entry = ctk.CTkEntry(
            container,
            width=width,
            height=50,
            corner_radius=16,
            fg_color=self.THEME["input_bg"],
            border_width=1.5,
            border_color=self.THEME["border"],  # Gris par défaut
            text_color=self.THEME["text_dark"],
            placeholder_text=placeholder,
            placeholder_text_color=self.THEME["text_gray"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold")
        )
        entry.pack()
        
        # Événements focus/blur
        def on_focus_in(event):
            entry.configure(border_color=self.THEME["primary"], border_width=2.3)  # Bleu 2px au focus
        
        def on_focus_out(event):
            entry.configure(border_color=self.THEME["border"], border_width=1)  # Gris 1px au blur
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        self.entries[key] = entry

    def _create_dropdown_field(self, parent, label, key, options, side="left", width=230):
        """Créer un champ dropdown avec style moderne et focus effects."""
        container = ctk.CTkFrame(parent, fg_color="transparent", width=width)
        if side == "left":
            container.pack(side="left", padx=(0, 15))
        else:
            container.pack(side="right")
        
        # Label
        label_widget = ctk.CTkLabel(
            container,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.THEME["label_text"],
            anchor="w"
        )
        label_widget.pack(anchor="w", pady=(0, 8), padx=(10,0))
        
        # Créer un frame qui ressemble à un dropdown - bordure grise par défaut
        dropdown_frame = ctk.CTkFrame(
            container,
            width=width,
            height=50,
            corner_radius=16,
            fg_color="#F7F9FB",
            border_width=1.5,
            border_color=self.THEME["border"]  # Gris par défaut
        )
        dropdown_frame.pack()
        dropdown_frame.pack_propagate(False)
        
        # Stocker le frame pour pouvoir changer sa bordure
        self.dropdown_frames[key] = dropdown_frame
        
        # Variable pour stocker la valeur sélectionnée
        selected_var = ctk.StringVar(value="SELECT OPTION")
        
        # Label qui affiche la valeur sélectionnée
        selected_label = ctk.CTkLabel(
            dropdown_frame,
            textvariable=selected_var,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_gray"],
            anchor="w"
        )
        selected_label.place(relx=0.05, rely=0.5, anchor="w")
        
        # Icône flèche (PNG)
        try:
            chevron_icon_path = os.path.join(self.icons_dir, "chevron-down.png")
            chevron_icon = ctk.CTkImage(
                light_image=Image.open(chevron_icon_path),
                dark_image=Image.open(chevron_icon_path),
                size=(12, 12)
            )
            arrow_label = ctk.CTkLabel(
                dropdown_frame,
                image=chevron_icon,
                text=""
            )
            arrow_label.place(relx=0.92, rely=0.5, anchor="center")
        except Exception as e:
            logger.warning(f"Could not load chevron icon: {e}")
            # Fallback avec texte
            arrow_label = ctk.CTkLabel(
                dropdown_frame,
                text="▼",
                font=ctk.CTkFont(size=10),
                text_color=self.THEME["text_gray"]
            )
            arrow_label.place(relx=0.92, rely=0.5, anchor="center")
        
        # Variable pour tracker le popup
        popup_window = {"window": None}
        
        def set_focus():
            """Mettre la bordure en bleu avec 2px"""
            dropdown_frame.configure(border_color=self.THEME["primary"], border_width=2)
        
        def remove_focus():
            """Remettre la bordure en gris avec 1px"""
            dropdown_frame.configure(border_color=self.THEME["border"], border_width=1)
        
        def toggle_dropdown(event=None):
            """Ouvrir/fermer le menu dropdown personnalisé"""
            # Si le popup existe déjà, le fermer
            if popup_window["window"] and popup_window["window"].winfo_exists():
                popup_window["window"].destroy()
                popup_window["window"] = None
                remove_focus()  # Enlever le focus quand on ferme
                return
            
            set_focus()  # Mettre le focus quand on ouvre
            
            # Créer le popup
            popup = ctk.CTkToplevel(self)
            popup.wm_overrideredirect(True)
            popup.configure(fg_color=self.THEME["white"])
            popup_window["window"] = popup
            
            # Positionner le popup sous le dropdown
            dropdown_frame.update_idletasks()
            x = dropdown_frame.winfo_rootx()
            y = dropdown_frame.winfo_rooty() + dropdown_frame.winfo_height() + 5
            
            # Container avec ombre
            popup_container = ctk.CTkFrame(
                popup,
                fg_color=self.THEME["white"],
                corner_radius=14,
                border_width=1.5,
                border_color="#E5E7EB"
            )
            popup_container.pack(padx=2, pady=2)
            
            # Scrollable frame pour les options
            # Calculer le width en fonction du dropdown (Status est plus petit)
            list_width = width - 100 if key == "status" else width - 50
            
            # Calculer la hauteur en fonction du nombre d'options
            option_height = 36  # Hauteur d'un bouton option
            calculated_height = len(options) * option_height + 16  # +16 pour le padding
            max_height = 200
            actual_height = min(calculated_height, max_height)
            
            scroll_frame = ctk.CTkScrollableFrame(
                popup_container,
                fg_color=self.THEME["white"],
                width=list_width,
                height=actual_height,
                scrollbar_button_color="#CBD5E1",
                scrollbar_button_hover_color="#9CA3AF"
            )
            scroll_frame.pack(padx=(8, 2), pady=8)  # Moins de padding à droite pour scrollbar collée
            
            def select_option(option):
                selected_var.set(option)
                selected_label.configure(text_color=self.THEME["text_dark"])
                popup.destroy()
                popup_window["window"] = None
                remove_focus()  # Enlever le focus après sélection
            
            # Ajouter les options
            for option in options:
                option_btn = ctk.CTkButton(
                    scroll_frame,
                    text=option,
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    fg_color="transparent",
                    hover_color="#F3F4F6",
                    text_color=self.THEME["text_dark"],
                    anchor="w",
                    height=32,  # Réduit de 36 à 32
                    command=lambda opt=option: select_option(opt)
                )
                option_btn.pack(fill="x", pady=2, padx=4)
            
            popup.update_idletasks()
            popup.geometry(f"+{x}+{y}")
            
            # Fermer en cliquant ailleurs - mais pas sur le dropdown lui-même
            def on_popup_click(e):
                # Vérifier si le clic est en dehors du popup ET du dropdown
                try:
                    if popup.winfo_exists():
                        widget = e.widget
                        # Ne pas fermer si on clique sur le dropdown frame
                        if widget not in [dropdown_frame, selected_label, arrow_label]:
                            popup.destroy()
                            popup_window["window"] = None
                            remove_focus()
                except:
                    pass
            
            # Bind après un court délai pour éviter la fermeture immédiate
            popup.after(100, lambda: popup.bind_all("<Button-1>", on_popup_click, add="+"))
            popup.focus_force()
        
        # Bind click events
        dropdown_frame.bind("<Button-1>", toggle_dropdown)
        selected_label.bind("<Button-1>", toggle_dropdown)
        arrow_label.bind("<Button-1>", toggle_dropdown)
        
        # Changer le curseur
        dropdown_frame.configure(cursor="hand2")
        selected_label.configure(cursor="hand2")
        arrow_label.configure(cursor="hand2")
        
        # Stocker la variable
        self.dropdowns[key] = selected_var

    def _create_date_picker(self, parent, label, key):
        """Créer un sélecteur de date avec dropdowns modernes."""
        container = ctk.CTkFrame(parent, fg_color="transparent", width=310)
        container.pack(side="right")
        
        # Label avec icône
        label_frame = ctk.CTkFrame(container, fg_color="transparent")
        label_frame.pack(anchor="w", pady=(0, 0))
        
        # Icône calendrier (PNG)
        try:
            calendar_icon_path = os.path.join(self.icons_dir, "calendar.png")
            calendar_icon = ctk.CTkImage(
                light_image=Image.open(calendar_icon_path),
                dark_image=Image.open(calendar_icon_path),
                size=(14, 14)
            )
            icon_label = ctk.CTkLabel(
                label_frame,
                image=calendar_icon,
                text=""
            )
            icon_label.pack(side="left", padx=(0, 5))
        except Exception as e:
            logger.warning(f"Could not load calendar icon: {e}")
            # Fallback sans icône
            pass
        
        label_widget = ctk.CTkLabel(
            label_frame,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.THEME["label_text"],
            anchor="w"
        )
        label_widget.pack(side="left")
        
        # Date inputs frame
        date_frame = ctk.CTkFrame(container, fg_color="transparent")
        date_frame.pack(fill="x")
        
        # Variables pour stocker les valeurs
        day_var = ctk.StringVar(value=str(datetime.now().day))
        month_var = ctk.StringVar(value=f"{datetime.now().month:02d}")
        year_var = ctk.StringVar(value=str(datetime.now().year + 1))
        
        # Day dropdown
        self._create_mini_dropdown(date_frame, "DAY", day_var, [str(i) for i in range(1, 32)], width=80, side="left", padx=(0, 10))
        
        # Month dropdown
        self._create_mini_dropdown(date_frame, "MONTH", month_var, [f"{i:02d}" for i in range(1, 13)], width=80, side="left", padx=(0, 10))
        
        # Year dropdown
        current_year = datetime.now().year
        year_options = [str(year) for year in range(current_year, current_year + 11)]
        self._create_mini_dropdown(date_frame, "YEAR", year_var, year_options, width=110, side="left")
        
        # Stocker les variables
        self.entries[f"{key}_day"] = day_var
        self.entries[f"{key}_month"] = month_var
        self.entries[f"{key}_year"] = year_var
    
    def _create_mini_dropdown(self, parent, label_text, variable, options, width, side="left", padx=(0, 0)):
        """Créer un mini dropdown pour la date avec focus effects."""
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(side=side, padx=padx)
        
        # Label
        label = ctk.CTkLabel(
            container,
            text=label_text,
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            text_color=self.THEME["text_gray"]
        )
        label.pack(pady=(0,0))
        
        # Frame qui ressemble à un dropdown - bordure grise par défaut
        dropdown_frame = ctk.CTkFrame(
            container,
            width=width,
            height=50,
            corner_radius=16,
            fg_color="#F7F9FB",
            border_width=1.5,
            border_color=self.THEME["border"]  # Gris par défaut
        )
        dropdown_frame.pack()
        dropdown_frame.pack_propagate(False)
        
        # Label affichant la valeur
        value_label = ctk.CTkLabel(
            dropdown_frame,
            textvariable=variable,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_medium"]
        )
        value_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Variable pour tracker le popup
        popup_window = {"window": None}
        
        def set_focus():
            """Mettre la bordure en bleu avec 2px"""
            dropdown_frame.configure(border_color=self.THEME["primary"], border_width=2)
        
        def remove_focus():
            """Remettre la bordure en gris avec 1px"""
            dropdown_frame.configure(border_color=self.THEME["border"], border_width=1)
        
        def toggle_dropdown(event=None):
            """Ouvrir/fermer le menu dropdown"""
            # Si le popup existe déjà, le fermer
            if popup_window["window"] and popup_window["window"].winfo_exists():
                popup_window["window"].destroy()
                popup_window["window"] = None
                remove_focus()
                return
            
            set_focus()
            
            # Créer le popup
            popup = ctk.CTkToplevel(self)
            popup.wm_overrideredirect(True)
            popup.configure(fg_color=self.THEME["white"])
            popup_window["window"] = popup
            
            # Positionner
            dropdown_frame.update_idletasks()
            x = dropdown_frame.winfo_rootx()
            y = dropdown_frame.winfo_rooty() + dropdown_frame.winfo_height() + 5
            
            # Container
            popup_container = ctk.CTkFrame(
                popup,
                fg_color=self.THEME["white"],
                corner_radius=16,
                border_width=1,
                border_color="#E5E7EB"
            )
            popup_container.pack(padx=2, pady=2)
            
            # Scrollable frame
            scroll_frame = ctk.CTkScrollableFrame(
                popup_container,
                fg_color=self.THEME["white"],
                width=width - 15,
                height=min(200, len(options) * 35),
                scrollbar_button_color="#CBD5E1",
                scrollbar_button_hover_color="#9CA3AF"
            )
            scroll_frame.pack(padx=(4, 2), pady=4)  # Padding réduit pour dates
            
            def select_option(option):
                variable.set(option)
                popup.destroy()
                popup_window["window"] = None
                remove_focus()
            
            # Ajouter les options
            for option in options:
                is_selected = (variable.get() == option)
                
                option_btn = ctk.CTkButton(
                    scroll_frame,
                    text=option,
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                    fg_color=self.THEME["primary"] if is_selected else "transparent",
                    hover_color=self.THEME["primary_hover"] if is_selected else "#F3F4F6",
                    text_color=self.THEME["white"] if is_selected else self.THEME["text_dark"],
                    corner_radius=8,
                    height=32,
                    command=lambda opt=option: select_option(opt)
                )
                option_btn.pack(fill="x", pady=2, padx=4)
            
            popup.update_idletasks()
            popup.geometry(f"+{x}+{y}")
            
            # Fermer en cliquant ailleurs - mais pas sur le dropdown lui-même
            def on_popup_click(e):
                try:
                    if popup.winfo_exists():
                        widget = e.widget
                        # Ne pas fermer si on clique sur le dropdown frame
                        if widget not in [dropdown_frame, value_label]:
                            popup.destroy()
                            popup_window["window"] = None
                            remove_focus()
                except:
                    pass
            
            # Bind après un court délai pour éviter la fermeture immédiate
            popup.after(100, lambda: popup.bind_all("<Button-1>", on_popup_click, add="+"))
            popup.focus_force()
        
        # Bind clicks
        dropdown_frame.bind("<Button-1>", toggle_dropdown)
        value_label.bind("<Button-1>", toggle_dropdown)
        
        # Curseur
        dropdown_frame.configure(cursor="hand2")
        value_label.configure(cursor="hand2")

    def _get_form_data(self):
        """Récupérer toutes les données du formulaire."""
        data = {}
        
        # Récupérer les champs de texte
        for key, entry in self.entries.items():
            if not key.endswith(("_day", "_month", "_year")):
                data[key] = entry.get().strip()
            elif key.endswith(("_day", "_month", "_year")):
                # Pour les dates, ce sont des StringVar
                if isinstance(entry, ctk.StringVar):
                    continue  # On les traite après
        
        # Récupérer les dropdowns (ce sont maintenant des StringVar)
        for key, var in self.dropdowns.items():
            if isinstance(var, ctk.StringVar):
                value = var.get()
                if value != "SELECT OPTION":
                    data[key] = value
                else:
                    data[key] = ""
        
        # Construire la date de garantie
        try:
            day_var = self.entries.get("warranty_date_day")
            month_var = self.entries.get("warranty_date_month")
            year_var = self.entries.get("warranty_date_year")
            
            if day_var and month_var and year_var:
                day = day_var.get() if isinstance(day_var, ctk.StringVar) else day_var.get().strip()
                month = month_var.get() if isinstance(month_var, ctk.StringVar) else month_var.get().strip()
                year = year_var.get() if isinstance(year_var, ctk.StringVar) else year_var.get().strip()
                
                if day and month and year:
                    data["warranty_date"] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                else:
                    data["warranty_date"] = ""
        except Exception as e:
            logger.warning(f"Error parsing warranty date: {e}")
            data["warranty_date"] = ""
        
        return data

    def _validate_form(self):
        """Valider les données du formulaire."""
        data = self._get_form_data()
        
        # Vérifications de base
        if not data.get("asset_model"):
            self._show_error("Asset Model is required")
            return False
        
        if not data.get("brand"):
            self._show_error("Brand is required")
            return False
        
        if not data.get("serial_number"):
            self._show_error("Serial Number is required")
            return False
        
        if len(data.get("serial_number", "")) > 9:
            self._show_error("Serial Number must be 9 characters or less")
            return False
        
        if not data.get("category"):
            self._show_error("Category is required")
            return False
        
        if not data.get("status"):
            self._show_error("Status is required")
            return False
        
        return True

    def _show_error(self, message):
        """Afficher un message d'erreur."""
        # Créer une petite popup d'erreur
        error_dialog = ctk.CTkToplevel(self)
        error_dialog.title("Error")
        error_dialog.geometry("350x150")
        error_dialog.transient(self)
        error_dialog.grab_set()
        error_dialog.resizable(False, False)
        
        # Centrer la fenêtre
        error_dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 350) // 2
        y = self.winfo_y() + (self.winfo_height() - 150) // 2
        error_dialog.geometry(f"+{x}+{y}")
        
        error_frame = ctk.CTkFrame(error_dialog, fg_color=self.THEME["white"])
        error_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        error_label = ctk.CTkLabel(
            error_frame,
            text=message,
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=self.THEME["text_dark"],
            wraplength=300
        )
        error_label.pack(pady=20)
        
        ok_btn = ctk.CTkButton(
            error_frame,
            text="OK",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=self.THEME["primary"],
            hover_color=self.THEME["primary_hover"],
            width=100,
            height=40,
            command=error_dialog.destroy
        )
        ok_btn.pack(pady=(0, 10))

    def _discard(self):
        """Fermer la fenêtre sans sauvegarder."""
        logger.info("Equipment registration discarded")
        self.destroy()

    def _reset(self):
        """Réinitialiser tous les champs du formulaire."""
        logger.info("Form reset")
        
        # Réinitialiser les champs de texte
        for key, entry in self.entries.items():
            if not key.endswith(("_day", "_month", "_year")):
                if isinstance(entry, ctk.CTkEntry):
                    entry.delete(0, "end")
        
        # Réinitialiser les dropdowns
        for key, var in self.dropdowns.items():
            if isinstance(var, ctk.StringVar):
                var.set("SELECT OPTION")
        
        # Réinitialiser les dates aux valeurs par défaut
        day_var = self.entries.get("warranty_date_day")
        month_var = self.entries.get("warranty_date_month")
        year_var = self.entries.get("warranty_date_year")
        
        if day_var and isinstance(day_var, ctk.StringVar):
            day_var.set(str(datetime.now().day))
        if month_var and isinstance(month_var, ctk.StringVar):
            month_var.set(f"{datetime.now().month:02d}")
        if year_var and isinstance(year_var, ctk.StringVar):
            year_var.set(str(datetime.now().year + 1))

    def _submit(self):
        """Soumettre le formulaire."""
        if self._validate_form():
            data = self._get_form_data()
            logger.info(f"Equipment registered: {data}")
            
            if callable(self.on_submit):
                self.on_submit(data)
            
            self.destroy()


# Exemple d'utilisation standalone
def main():
    """Test de la fenêtre d'ajout d'équipement"""
    
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Add Equipment Window - Test")
    root.geometry("800x600")
    root.configure(fg_color="#F8FAFC")

    def handle_submit(data):
        """Fonction callback pour gérer la soumission"""
        print("\n=== Equipment Registered ===")
        for key, value in data.items():
            print(f"{key}: {value}")
    
    # Bouton pour ouvrir la fenêtre
    open_btn = ctk.CTkButton(
        root,
        text="Open Add Equipment Window",
        font=ctk.CTkFont(size=14, weight="bold"),
        height=50,
        command=lambda: AddEquipmentWindow(root, on_submit=handle_submit)
    )
    open_btn.pack(expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()