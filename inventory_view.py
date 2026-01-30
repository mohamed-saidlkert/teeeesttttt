import os
import logging
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont
from requests import options
from app.views.filter_window import FilterWindow
from app.views.add_window import AddEquipmentWindow

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Shared icons directory (requested)
ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))


  

class StatusSelector(ctk.CTkFrame):
    """Single-box control que vous aviez avant"""
    def __init__(self, parent, values, command=None, initial="ALL STATUS", width=200,
                 height=44, corner_radius=18, theme=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.values = values
        self.command = command
        self.width = width
        self.height = height
        self.corner_radius = corner_radius
        self._theme = theme or {
            "bg": "#FFFFFF",
            "hover": "#F8FAFC",
            "border": "#E5E7EB",
            "text_gray": "#9CA3AF",
            "text_dark": "#1F2937"
        }
        self._icon_cache = {}
        self.current = ctk.StringVar(value=initial)

        self.box = ctk.CTkFrame(
            self,
            width=self.width,
            height=self.height,
            corner_radius=self.corner_radius,
            fg_color=self._theme["bg"],
        )
        self.box.pack_propagate(False)
        self.box.pack()

        self.title_label = ctk.CTkLabel(
            self.box,
            text="STATUS VIEW",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=self._theme["text_gray"],
            anchor="w"
        )

        arrow_icon = self._load_icon_image("arrow", size=(16, 16))
        sel_width = max(1, self.width - 120)
        self.selected_label = ctk.CTkLabel(
            self.box,
            text=self.current.get(),
            image=arrow_icon,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self._theme["text_dark"],
            anchor="w",
            width=sel_width,
            compound="right",
            padx=10,
        )

        self.title_label.pack(side="left", padx=(12, 8), pady=6)
        self.selected_label.pack(side="right", padx=(8, 12), pady=6)

        for widget in (self.box, self.title_label, self.selected_label):
            widget.bind("<Button-1>", lambda e: self._toggle_popup())
            widget.configure(cursor="hand2")

        self.popup = None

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
            p = os.path.join(ICONS_DIR, name)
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

    def _toggle_popup(self):
        if self.popup and self.popup.winfo_exists():
            self._close_popup()
            return

        self.update_idletasks()
        self.popup = ctk.CTkToplevel(self)
        self.popup.wm_overrideredirect(True)
        self.popup.configure(fg_color=self._theme["bg"])

        bx = self.box.winfo_rootx()
        by = self.box.winfo_rooty()
        bh = self.box.winfo_height()
        bw = self.box.winfo_width()

        container = ctk.CTkFrame(
            self.popup,
            fg_color=self._theme["bg"],
            corner_radius=12,
            border_width=1,
            border_color=self._theme["border"]
        )
        container.pack_propagate(False)
        container.pack(padx=0, pady=0)

        total_height = len(self.values) * 36 + (6 * 2)
        container.configure(width=150, height=total_height)

        for i, val in enumerate(self.values):
            lbl = ctk.CTkLabel(
                container,
                text=val,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=self._theme["text_dark"],
                fg_color="transparent",
                anchor="w",
                width=self.width - 7,
                height=36
            )
            lbl.pack(fill="x", padx=(25, 4), pady=(6 if i == 0 else 0, 0))
            lbl.bind("<Enter>", lambda e, w=lbl: w.configure(fg_color=self._theme["hover"]))
            lbl.bind("<Leave>", lambda e, w=lbl: w.configure(fg_color="transparent"))
            lbl.bind("<Button-1>", lambda e, v=val: self._on_select(v))
            lbl.configure(cursor="hand2")

        self.popup.update_idletasks()
        self.popup.geometry(f"+{bx + bw - self.width}+{by + bh + 6}")

        self.popup.bind("<FocusOut>", lambda e: self._close_popup())
        self.popup.bind("<Escape>", lambda e: self._close_popup())
        self.popup.focus_force()

    def _on_select(self, value):
        self.current.set(value)
        self.selected_label.configure(text=f"{self.current.get()}")
        if callable(self.command):
            try:
                self.command(value)
            except Exception:
                logger.exception("Error in status change callback")
        self._close_popup()

    def _close_popup(self):
        if self.popup and self.popup.winfo_exists():
            try:
                self.popup.destroy()
            except Exception:
                pass
        self.popup = None

    def set(self, value):
        self.current.set(value)
        self.selected_label.configure(text=f"{self.current.get()}")


class InventoryView(ctk.CTkFrame):
    ICONS_DIR = ICONS_DIR

    THEME = {
        "bg": "#F0F4F9",
        "primary": "#166FFF",
        "primary_hover": "#5899FA",
        "text_dark": "#1E293B",
        "text_gray": "#9CA3AF",
        "text_medium": "#4B5563",
        "border": "#E5E7EB",
        "white": "#FFFFFF",
        "card_bg": "#FBFCFD",
        "icon_bg": "#F1F1F1",
        "row_hover": "#F8FAFC",
        "success_bg": "#F0FDF4",
        "success_text": "#2FC967",
        "warning_bg": "#FFF7ED",
        "warning_text": "#F97316",
        "inactive_bg": "#E5E7EB",
        "inactive_text": "#6B7280"
    }

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(fg_color=self.THEME["bg"], corner_radius=0)
        self.pack(fill="both", expand=True)
        self._icon_cache = {}
        
        # Variable pour tracker la ligne avec les boutons visibles
        self.active_row = None

        # Données d'inventaire (exemples)
        self.inventory_data = [
            {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001239-X", "id": "#ID213F0G", "brand": "MICROSOFT", "category": "PC", "location": "OFFICE 201", "status": "•  ACTIVE"},
            {"icon": "printer", "name": "HP LASERJET PRO", "serial": "SN-9928-HP", "id": "#PRT9928", "brand": "HP", "category": "PRINTER", "location": "RECEPTION", "status": "•  AVAILABLE"},
            {"icon": "server", "name": "DELL POWEREDGE", "serial": "SN-DL-102", "id": "#SRV102", "brand": "DELL", "category": "STORAGE", "location": "IT SERVER ROOM", "status": "•  MAINTENANCE"},
            {"icon": "smartphone", "name": "IPHONE 13 PRO", "serial": "SN-APL-456", "id": "#PHN456", "brand": "APPLE", "category": "PHONE", "location": "OFFICE 105", "status": "•  ACTIVE"},
            {"icon": "monitor", "name": "LENOVO THINKPAD", "serial": "SN-LEN-789", "id": "#LTP789", "brand": "LENOVO", "category": "PC", "location": "OFFICE 302", "status": "•  RETIRED"},
            {"icon": "monitor", "name": "SURFACE LAPTOP", "serial": "SN-001239-X", "id": "#ID213F0G", "brand": "MICROSOFT", "category": "PC", "location": "OFFICE 201", "status": "•  ACTIVE"},
            {"icon": "printer", "name": "HP LASERJET PRO", "serial": "SN-9928-HP", "id": "#PRT9928", "brand": "HP", "category": "PRINTER", "location": "RECEPTION", "status": "•  AVAILABLE"},
            {"icon": "server", "name": "DELL POWEREDGE", "serial": "SN-DL-102", "id": "#SRV102", "brand": "DELL", "category": "STORAGE", "location": "IT SERVER ROOM", "status": "•  MAINTENANCE"},
            {"icon": "smartphone", "name": "IPHONE 13 PRO", "serial": "SN-APL-456", "id": "#PHN456", "brand": "APPLE", "category": "PHONE", "location": "OFFICE 105", "status": "•  ACTIVE"},
            {"icon": "monitor", "name": "LENOVO THINKPAD", "serial": "SN-LEN-789", "id": "#LTP789", "brand": "LENOVO", "category": "PC", "location": "OFFICE 302", "status": "•  RETIRED"},
        ]

        self._create_ui()

    def _create_ui(self):
        title_row = ctk.CTkFrame(self, fg_color="transparent")
        title_row.pack(fill="x", padx=40, pady=(24, 20))

        title = ctk.CTkLabel(
            title_row,
            text="Inventory List",
            font=ctk.CTkFont(family="Segoe UI", size=35, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        title.pack(side="left")

        # ADD ASSET button
        add_icon = self._load_icon_image("plus-480", size=(18, 18))
        add_btn = ctk.CTkButton(
            title_row,
            text="  Add Equipment".upper(),
            text_color=self.THEME["white"],
            image=add_icon,
            fg_color=self.THEME["primary"],
            hover_color=self.THEME["primary_hover"],
            corner_radius=15,
            height=55,
            width=200,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.add_product,
            compound="left"
        )
        add_btn.pack(side="right", padx=(0, 0))

        # FILTER ENGINE button
        filter_icon = self._load_icon_image("filter", size=(18, 18))
        if not filter_icon:
            filter_icon = self._create_filter_icon()

        filter_btn = ctk.CTkButton(
            title_row,
            text="   FILTER ENGINE",
            image=filter_icon,
            fg_color=self.THEME["white"],
            text_color="#6B7280",
            hover_color=self.THEME["row_hover"],
            corner_radius=15,
            height=55,
            width=170,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self._open_filter_window,
            compound="left"
        )
        filter_btn.pack(side="right", padx=(0, 12))

        # Table card
        table_card = ctk.CTkFrame(
            self,
            fg_color=self.THEME["white"],
            corner_radius=40
        )
        table_card.pack(fill="both", expand=True, padx=40, pady=(0, 40))

        # Table Header
        header = ctk.CTkFrame(table_card, fg_color="transparent", height=60)
        header.pack(fill="x", padx=40, pady=(8, 8))

        separator = ctk.CTkFrame(table_card, fg_color="#E5E7EB", height=1)
        separator.pack(fill="x", pady=0)

        labels = [
            ("PRODUCT DETAILS", 0.0),
            ("ID/BRAND", 0.265),
            ("CATEGORY", 0.425),
            ("LOCATION", 0.575),
            ("STATUS", 0.75),
            ("ACTIONS", 0.87)
        ]

        padding = {
            "PRODUCT DETAILS": (10, 0),
            "ID/BRAND": (0, 0),
            "CATEGORY": (0, 0),
            "LOCATION": (0, 0),
            "STATUS": (0, 0),
            "ACTIONS": (40, 0)
        }

        for text, relx in labels:
            label_frame = ctk.CTkFrame(header, fg_color="transparent")
            label_frame.place(relx=relx, rely=0.5, anchor="w")

            ctk.CTkLabel(
                label_frame,
                text=text.upper(),
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=self.THEME["text_gray"]
            ).pack(padx=padding[text])

        # Table Content
        scroll = ctk.CTkScrollableFrame(
            table_card, 
            fg_color="transparent",
            scrollbar_fg_color=self.THEME["white"],         
            scrollbar_button_color="#CBD5E1",     
            scrollbar_button_hover_color=self.THEME["text_gray"]
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        for item in self.inventory_data:
            self._create_row(scroll, item)

    def _create_row(self, parent, data):
        row = ctk.CTkFrame(parent, fg_color="transparent", height=90, corner_radius=15)
        row.pack(fill="x", pady=2, padx=5)

        # Variables pour l'animation
        animation_running = {"value": False}
        
        def on_enter(event):
            row.configure(fg_color=self.THEME["row_hover"])

        def on_leave(event):
            row.configure(fg_color="transparent")

        icon_container = ctk.CTkFrame(
            row,
            width=50,
            height=50,
            corner_radius=15,
            fg_color=self.THEME["icon_bg"]
        )
        icon_container.place(x=20, rely=0.5, anchor="w")

        icon_img = self._load_icon_image(data.get("icon"), size=(20, 20))
        if icon_img:
            icon_label = ctk.CTkLabel(
                icon_container,
                image=icon_img,
                text="",
                fg_color=self.THEME["icon_bg"]
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")
            icon_label.bind("<Enter>", on_enter)
            icon_label.bind("<Leave>", on_leave)

        name_label = ctk.CTkLabel(
            row,
            text=data.get("name", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        name_label.place(relx=0.08, rely=0.4, anchor="w")

        serial_label = ctk.CTkLabel(
            row,
            text=data.get("serial", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_gray"]
        )
        serial_label.place(relx=0.08, rely=0.63, anchor="w")

        id_label = ctk.CTkLabel(
            row,
            text=data.get("id", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        id_label.place(relx=0.27, rely=0.4, anchor="w")

        brand_label = ctk.CTkLabel(
            row,
            text=data.get("brand", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=self.THEME["text_gray"]
        )
        brand_label.place(relx=0.27, rely=0.63, anchor="w")

        category_label = ctk.CTkLabel(
            row,
            text=data.get("category", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        category_label.place(relx=0.43, rely=0.5, anchor="w")

        location_label = ctk.CTkLabel(
            row,
            text=data.get("location", "").upper(),
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.THEME["text_dark"]
        )
        location_label.place(relx=0.58, rely=0.5, anchor="w")

        status_text = data.get("status", "").upper()
        text_color, border_color, bg_color = self._status_colors(status_text)

        # Calculer la largeur du badge en fonction du texte
        text_length = len(status_text)
        badge_width = max(90, text_length * 8 + 24)

        # Utiliser un Frame pour le badge
        badge = ctk.CTkFrame(
            row,
            fg_color=bg_color,
            border_color=border_color,
            border_width=2,
            corner_radius=13,
            height=32,
            width=badge_width
        )
        badge.pack_propagate(False)
        badge.place(relx=0.75, rely=0.5, anchor="w")
        
        status_label = ctk.CTkLabel(
            badge,
            text=status_text.upper(),
            text_color=text_color,
            font=ctk.CTkFont(family="Tahoma", size=12, weight="bold"),
            fg_color="transparent",
            anchor="w"
        )
        status_label.pack(side="left", padx=(12, 12), pady=0)
        
        # Actions container - Position initiale cachée
        actions_container = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )
        actions_container.place(relx=1.05, rely=0.5, anchor="center")
        
        # Edit button with icon switching
        edit_icon_normal = self._load_icon_image("pen", size=(16, 16))
        edit_icon_hover = self._load_icon_image("pen-blue", size=(16, 16))
        
        edit_btn = ctk.CTkButton(
            actions_container,
            text="",
            image=edit_icon_normal,
            width=36,
            height=36,
            corner_radius=10,
            fg_color=self.THEME["white"],
            hover_color=self.THEME["white"],
            border_width=1,
            border_color=self.THEME["border"],
            command=lambda d=data: self._edit_item(d)
        )
        edit_btn.pack(side="left", padx=4)
        
        # Delete button with icon switching
        delete_icon_normal = self._load_icon_image("trash-red", size=(16, 16))
        delete_icon_hover = self._load_icon_image("trash-white", size=(16, 16))
        
        delete_btn = ctk.CTkButton(
            actions_container,
            text="",
            image=delete_icon_normal,
            width=36,
            height=36,
            corner_radius=10,
            fg_color="#FEF2F2",
            hover=False,
            border_width=1,
            border_color="#FCA5A5",
            command=lambda d=data: self._delete_item(d)
        )
        delete_btn.pack(side="left", padx=4)
        
        # Variables pour gérer l'état
        animation_state = {
            "current_animation": None,
            "is_visible": False
        }
        
        # Fonction d'animation simplifiée
        def animate_buttons(direction="show"):
            if animation_state["current_animation"] is not None:
                try:
                    row.after_cancel(animation_state["current_animation"])
                except:
                    pass
                animation_state["current_animation"] = None
            
            if direction == "show" and animation_state["is_visible"]:
                return
            if direction == "hide" and not animation_state["is_visible"]:
                return
            
            animation_state["is_visible"] = (direction == "show")
            
            start_relx = 1.05 if direction == "show" else 0.93
            end_relx = 0.93 if direction == "show" else 1.05
            steps = 6
            duration = 120
            delay = max(1, duration // steps)
            
            current_step = [0]
            
            def step():
                if current_step[0] <= steps:
                    progress = current_step[0] / steps
                    ease = 1 - pow(1 - progress, 3)
                    new_relx = start_relx + (end_relx - start_relx) * ease
                    try:
                        actions_container.place(relx=new_relx, rely=0.5, anchor="center")
                    except:
                        return
                    current_step[0] += 1
                    animation_state["current_animation"] = row.after(delay, step)
                else:
                    animation_state["current_animation"] = None
                    try:
                        actions_container.place(relx=end_relx, rely=0.5, anchor="center")
                    except:
                        pass
            
            step()
        
        # Toggle les boutons au clic
        def toggle_buttons(event):
            if self.active_row == animation_state:
                animate_buttons("hide")
                self.active_row = None
            else:
                if self.active_row is not None and self.active_row != animation_state:
                    if "hide_func" in self.active_row:
                        self.active_row["hide_func"]()
                
                animate_buttons("show")
                self.active_row = animation_state
                animation_state["hide_func"] = lambda: animate_buttons("hide")
        
        def row_enter(event):
            on_enter(event)
        
        def row_leave(event):
            on_leave(event)
        
        row.bind("<Enter>", row_enter)
        row.bind("<Leave>", row_leave)
        row.bind("<Button-1>", toggle_buttons)
        
        def buttons_enter(e):
            on_enter(e)
        
        def buttons_leave(e):
            on_leave(e)
        
        actions_container.bind("<Enter>", buttons_enter)
        actions_container.bind("<Leave>", buttons_leave)
        edit_btn.bind("<Enter>", buttons_enter)
        edit_btn.bind("<Leave>", buttons_leave)
        delete_btn.bind("<Enter>", buttons_enter)
        delete_btn.bind("<Leave>", buttons_leave)
        
        # Bind hover events pour changer les icônes
        def edit_icon_enter(e):
            edit_btn.configure(image=edit_icon_hover)
        
        def edit_icon_leave(e):
            edit_btn.configure(image=edit_icon_normal)
        
        def delete_icon_enter(e):
            delete_btn.configure(
                image=delete_icon_hover, 
                fg_color="#EF4444",
                border_color="#DC2626"
            )
        
        def delete_icon_leave(e):
            delete_btn.configure(
                image=delete_icon_normal, 
                fg_color="#FEF2F2",
                border_color="#FCA5A5"
            )
        
        def edit_full_enter(e):
            buttons_enter(e)
            edit_icon_enter(e)
        
        def edit_full_leave(e):
            buttons_leave(e)
            edit_icon_leave(e)
        
        def delete_full_enter(e):
            buttons_enter(e)
            delete_icon_enter(e)
        
        def delete_full_leave(e):
            buttons_leave(e)
            delete_icon_leave(e)
        
        edit_btn.bind("<Enter>", edit_full_enter)
        edit_btn.bind("<Leave>", edit_full_leave)
        delete_btn.bind("<Enter>", delete_full_enter)
        delete_btn.bind("<Leave>", delete_full_leave)

        # Bind hover sur tous les enfants de la row
        for child in row.winfo_children():
            if child != actions_container:
                child.bind("<Enter>", row_enter)
                child.bind("<Leave>", row_leave)
                child.bind("<Button-1>", toggle_buttons)
                if isinstance(child, ctk.CTkFrame) and child != actions_container:
                    for sub_child in child.winfo_children():
                        sub_child.bind("<Enter>", row_enter)
                        sub_child.bind("<Leave>", row_leave)
                        sub_child.bind("<Button-1>", toggle_buttons)

    def _status_colors(self, status_text):
        """Return (text_color, border_color, background_color) for status badge"""
        if status_text == "•  ACTIVE":
            return ("#1CBD87", "#C6EFE0", "#F0FBF7")
        elif status_text == "•  MAINTENANCE":
            return ("#F59E0B", "#FCE8C5", "#FEF9F0")
        elif status_text == "•  AVAILABLE":
            return ("#3B82F6", "#CEDEFB", "#F0F4FC")
        elif status_text == "•  RETIRED":
            return ("#EF4444", "#FBD2D2", "#FEF3F3")
        else:
            return (self.THEME["text_medium"], self.THEME["border"], self.THEME["icon_bg"])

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

        # Placeholder
        try:
            w, h = size
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            bg_color = (248, 250, 252, 255)
            draw.ellipse((0, 0, w - 1, h - 1), fill=bg_color)

            initial = (base_name[0] if base_name else "?").upper()
            font_size = max(10, int(min(w, h) * 0.5))
            try:
                f = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
            except Exception:
                try:
                    f = ImageFont.truetype("arial.ttf", font_size)
                except Exception:
                    f = ImageFont.load_default()

            text_bbox = draw.textbbox((0, 0), initial, font=f)
            text_w = text_bbox[2] - text_bbox[0]
            text_h = text_bbox[3] - text_bbox[1]
            text_x = (w - text_w) / 2
            text_y = (h - text_h) / 2
            draw.text((text_x, text_y), initial, fill=(75, 85, 99, 255), font=f)

            ctk_img = ctk.CTkImage(light_image=img, size=size)
            self._icon_cache[key] = ctk_img
            return ctk_img
        except Exception:
            logger.exception("Error generating placeholder icon for '%s'", base_name)

        self._icon_cache[key] = None
        return None

    def _create_filter_icon(self):
        """Créer une icône filtre basique en PIL"""
        size = (18, 18)
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        draw.line([(2, 2), (16, 2), (9, 14), (2, 2)], fill=(22, 111, 255, 255), width=2)

        ctk_img = ctk.CTkImage(light_image=img, size=size)
        return ctk_img

    def _open_filter_window(self):
        """Ouvrir la fenêtre de filtre"""
        FilterWindow(self, on_apply=self._apply_filters)

    def _apply_filters(self, filters):
        """Appliquer les filtres sélectionnés"""
        logger.info(f"Applied filters: {filters}")

    def _edit_item(self, data):
        """Modifier un élément de l'inventaire"""
        logger.info(f"Edit item: {data.get('name')} - {data.get('id')}")
        
    def _delete_item(self, data):
        """Supprimer un élément de l'inventaire"""
        logger.info(f"Delete item: {data.get('name')} - {data.get('id')}")

    def add_product(self):
        """Ouvrir la fenêtre d'ajout d'équipement"""
        logger.info("Opening Add Equipment window")
        
        # Créer et afficher la fenêtre AddEquipmentWindow
        add_window = AddEquipmentWindow(
            parent=self.winfo_toplevel(),
            on_submit=self._on_equipment_added,
            icons_dir=self.ICONS_DIR
        )
    
    def _on_equipment_added(self, data):
        """Callback appelé quand un nouvel équipement est ajouté"""
        logger.info(f"New equipment added: {data}")
        
        # Ajouter le nouvel équipement aux données
        new_item = {
            "icon": self._get_icon_from_category(data.get("category", "")),
            "name": data.get("asset_model", "").upper(),
            "serial": data.get("serial_number", "").upper(),
            "id": f"#ID{data.get('serial_number', '')[:6].upper()}",
            "brand": data.get("brand", "").upper(),
            "category": data.get("category", "").upper(),
            "location": data.get("assigned_area", "").upper(),
            "status": f"•  {data.get('status', 'ACTIVE').upper()}"
        }
        
        # Ajouter aux données d'inventaire
        self.inventory_data.append(new_item)
        
        # Rafraîchir l'affichage
        for widget in self.winfo_children():
            widget.destroy()
        self._create_ui()
    
    def _get_icon_from_category(self, category):
        """Mapper une catégorie à un nom d'icône"""
        category_icons = {
            "PC": "monitor",
            "PRINTER": "printer",
            "PHONE": "smartphone",
            "STORAGE": "server",
            "MONITOR": "monitor",
            "KEYBOARD": "keyboard",
            "SERVER": "server"
        }
        return category_icons.get(category.upper(), "monitor")

        
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Inventory System")
    root.geometry("1400x800")

    view = InventoryView(root)

    root.mainloop()