import logging
import os
import math
import customtkinter as ctk
from PIL import Image, ImageTk, ImageChops

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Pillow resampling compatibility
try:
    RESAMPLE = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE = Image.Resampling.BILINEAR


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


class Sidebar(ctk.CTkFrame):
    ICONS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "icons"))
    # Add IMAGES_DIR so we can load the header/logo image at the top of the sidebar
    IMAGES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "images"))

    # Animation parameters
    _ANIM_STEPS = 5
    _ANIM_INTERVAL_MS = 12 # 8 * 18 ≈ 144ms total

    def __init__(self, parent, on_menu_click=None, width=500, **kwargs):
        super().__init__(parent, **kwargs)

        # Visual base: subtle light blue background similar to screenshot
        self.configure(fg_color="#FFFFFF", width=width, corner_radius=0)
        self.on_menu_click = on_menu_click
        self.active_button = None

        # Image caches
        # { base_name: {"black": PhotoImage, "white": PhotoImage} }
        self._icon_images = {}
        # blended cache: { (base_name, step_index): PhotoImage }
        self._blend_cache = {}
        # Keep loaded small images (e.g. logo) to prevent GC
        self._images = {}

        # Buttons mapping
        self.menu_buttons = {}

        # Menu items
        self.menu_items = [
            {"name": "Dashboard", "icon": "dashboard"},
            {"name": "Inventory", "icon": "inventory"},
            {"name": "Map", "icon": "map"},
            {"name": "Setting", "icon": "setting"},
            {"name": "Help", "icon": "help"},
        ]

        # Top: show the logo image at the beginning of the sidebar (moved from header)
        self._create_brand()

        # Menu buttons
        for i, item in enumerate(self.menu_items):
            btn = self._create_menu_button(item["name"], item["icon"], row=i + 1)
            self.menu_buttons[item["name"]] = btn

        # Spacer to push Leave to bottom
        spacer_row = len(self.menu_items) + 2
        self.grid_rowconfigure(spacer_row, weight=1)

        # Leave
        self._create_leave_button(row=spacer_row + 1)

        # Default active
        if "Inventory" in self.menu_buttons:
            self.set_active_button(self.menu_buttons["Inventory"])

    def _create_brand(self):
        """
        Place the logo image at the top of the sidebar. If image not found,
        keep a spacer to preserve layout.
        """
        candidates = ["logo.png", "techmanage_logo.png", "brand.png"]
        logo_photo = None
        for name in candidates:
            p = os.path.join(self.IMAGES_DIR, name)
            if os.path.exists(p):
                try:
                    # AUGMENTEZ target_width pour agrandir l'image
                    target_width = 280  # Augmenté de 180 à 280
                    img = Image.open(p).convert("RGBA")
                    aspect_ratio = img.height / img.width
                    new_height = int(target_width * aspect_ratio)
                    pil = img.resize((target_width, new_height), RESAMPLE)
                    photo = ImageTk.PhotoImage(pil)
                    self._images["logo"] = photo  # prevent GC
                    logo_photo = photo
                    break
                except Exception:
                    logger.exception("Error loading sidebar logo %s", p)
                    logo_photo = None
                    break

        if logo_photo:
            # Frame plus grand pour le logo
            logo_frame = ctk.CTkFrame(self, fg_color="transparent", height=120)  # Augmenté de 72 à 120
            logo_frame.grid(row=0, column=0, padx=35, pady=(25, 15), sticky="ew")  # pady augmenté
            logo_frame.grid_columnconfigure(0, weight=1)
            logo_frame.grid_propagate(False)
            
            # Centrer le logo horizontalement
            logo_label = ctk.CTkLabel(logo_frame, image=logo_photo, text="", fg_color="transparent")
            logo_label.pack(anchor="center")  # Centré au lieu de placé à gauche
        else:
            # Fallback spacer to preserve layout if no image available
            spacer_frame = ctk.CTkFrame(self, fg_color="transparent", height=56)
            spacer_frame.grid(row=0, column=0, padx=25, pady=(18, 8), sticky="ew")
            spacer_frame.grid_columnconfigure(0, weight=1)

    def _try_load_image(self, path, size):
        try:
            if not os.path.exists(path):
                return None
            img = Image.open(path).convert("RGBA")
            img = img.resize(size, RESAMPLE)
            return img
        except Exception:
            logger.exception("Erreur lors du chargement de l'image %s", path)
            return None

    def _pil_to_photo(self, pil_img):
        try:
            return ImageTk.PhotoImage(pil_img)
        except Exception:
            logger.exception("Erreur conversion PIL -> PhotoImage")
            return None
        
    def _add_padding_to_icon(self, pil_img, padding_x=8, padding_y=8):
        """
        Ajoute un padding transparent autour de l'icône.
        padding_x: padding gauche et droite
        padding_y: padding haut et bas
        """
        if pil_img is None:
            return None
        try:
            old_size = pil_img.size
            new_size = (old_size[0] + padding_x * 2, old_size[1] + padding_y * 2)
            new_img = Image.new("RGBA", new_size, (0, 0, 0, 0))
            new_img.paste(pil_img, (padding_x, padding_y))
            return new_img
        except Exception:
            logger.exception("Erreur ajout padding icône")
            return pil_img

    def _load_icon_variants(self, base_name, size=(35, 35)):
        """
        Load black and white variant PIL Images (not PhotoImage yet).
        We keep PIL Image for blending, then convert to PhotoImage as needed.
        """
        if base_name in self._icon_images and isinstance(self._icon_images[base_name].get("black"), Image.Image):
            return self._icon_images[base_name]

        variants = {"black": None, "white": None}

        candidates = {
            "black": [
                f"{base_name}_black.png",
                f"{base_name}-black.png",
                f"{base_name}.png",  # fallback single file as black
            ],
            "white": [f"{base_name}_white.png", f"{base_name}-white.png"],
        }

        for color, names in candidates.items():
            for name in names:
                p = os.path.join(self.ICONS_DIR, name)
                pil_img = self._try_load_image(p, size)
                if pil_img:
                    pil_img = self._add_padding_to_icon(pil_img, padding_x=15, padding_y=10)
                    variants[color] = pil_img
                    break

        # If white missing, fallback to black (so blending works)
        if variants["white"] is None and variants["black"] is not None:
            variants["white"] = variants["black"].copy()

        # store PIL images (not yet converted)
        self._icon_images[base_name] = variants
        return variants

    def _get_blended_icon(self, base_name, step_index):
        """
        Return PhotoImage corresponding to blending black->white at given discrete step index.
        step_index in [0, _ANIM_STEPS] where 0 = black, _ANIM_STEPS = white.
        Caches results.
        """
        key = (base_name, step_index)
        if key in self._blend_cache:
            return self._blend_cache[key]

        variants = self._load_icon_variants(base_name)
        black = variants.get("black")
        white = variants.get("white")
        if black is None:
            # no icon at all
            return None

        t = step_index / float(self._ANIM_STEPS)
        try:
            # Ensure same mode & size
            if white is None:
                white = black.copy()
            if black.size != white.size:
                white = white.resize(black.size, RESAMPLE)
            blended = Image.blend(black, white, t).convert("RGBA")
            photo = self._pil_to_photo(blended)
            self._blend_cache[key] = photo
            return photo
        except Exception:
            logger.exception("Erreur blending icon %s step %s", base_name, step_index)
            return None

    def _compute_button_width(self):
        """
        Compute a comfortable width for menu buttons based on the sidebar width.
        This function does not change any of the existing constants in the module,
        it only derives a width from the configured sidebar width for better readability.
        """
        try:
            sidebar_w = int(self.cget("width"))
        except Exception:
            sidebar_w = 500
        # Reserve some horizontal padding so the buttons don't touch the edges.
        # Keep a reasonable minimum width.
        computed = max(100, sidebar_w - 280)
        return computed

    def _create_menu_button(self, text, icon_base, row):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent", height=56)
        btn_frame.grid(row=row, column=0, padx=20, pady=(8, 8), sticky="ew")
        btn_frame.grid_columnconfigure(0, weight=1)

        # Load variants (PIL)
        self._load_icon_variants(icon_base, size=(45, 45))

        # default images (black)
        img0 = self._get_blended_icon(icon_base, 0)

        # Colors
        inactive_bg = "#FFFFFF"
        inactive_text = "#6B7280"
        hover_bg = "#5899FA"  # subtle light hover
        hover_text = "#585858"  
        active_bg = "#166FFF"
        active_text = "#FFFFFF"

        # compute a wider button width for readability
        btn_width = self._compute_button_width()

        btn = ctk.CTkButton(
            master=btn_frame,
            text=f" {text}".upper(),
            image=img0,
            compound="left",
            fg_color=inactive_bg,
            hover=False,  # we handle hover manually for smooth animation
            corner_radius=12,
            height=56,
            width=btn_width,    # <-- widened button
            anchor="w",
            text_color=inactive_text,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=lambda t=text, b=None: self.menu_clicked(t, btn),
        )
        btn.grid(row=0, column=0, sticky="ew")

        # Store metadata
        btn.icon_base = icon_base
        btn._icon_blend_steps = self._ANIM_STEPS
        btn._inactive_bg = inactive_bg
        btn._inactive_text = inactive_text
        btn._hover_bg = hover_bg
        btn._active_bg = active_bg
        btn._active_text = active_text
        btn._hover_text = hover_text

        # Animation state
        btn._anim_progress = 0.0  # 0 = black, 1 = white
        btn._anim_target = 0.0
        btn._anim_job = None

        # Bind enter/leave for hover
        btn.bind("<Enter>", lambda e, b=btn: self._on_button_enter(b))
        btn.bind("<Leave>", lambda e, b=btn: self._on_button_leave(b))

        return btn

    def _create_leave_button(self, row):
        leave_frame = ctk.CTkFrame(self, fg_color="transparent", height=64)
        leave_frame.grid(row=row, column=0, padx=20, pady=20, sticky="ew")
        leave_frame.grid_columnconfigure(0, weight=1)

        self._load_icon_variants("leave", size=(45, 45))
        img0 = self._get_blended_icon("leave", 0)

        # compute a wider width for the leave button as well
        leave_width = self._compute_button_width()

        # Couleurs spécifiques pour le bouton Leave
        leave_bg = "#FEF2F2"  # Rouge très clair (background par défaut)
        leave_hover_bg = "#FEE5E5"  # Rouge un peu plus foncé au hover
        leave_text = "#DD2A2A"  # Texte rouge

        btn = ctk.CTkButton(
            master=leave_frame,
            text=f" Leave".upper(),
            image=img0,
            compound="left",
            fg_color=leave_bg,
            hover=False,
            corner_radius=12,
            height=64,
            width=leave_width,   # <-- widened leave button
            anchor="w",
            text_color=leave_text,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=lambda: self.menu_clicked("Leave", None),
        )
        btn.grid(row=0, column=0, sticky="ew")

        btn.icon_base = "leave"
        btn._icon_blend_steps = self._ANIM_STEPS
        btn._anim_progress = 0.0
        btn._anim_target = 0.0
        btn._anim_job = None
        
        # Stocker les couleurs spécifiques pour Leave
        btn._inactive_bg = leave_bg
        btn._hover_bg = leave_hover_bg
        btn._inactive_text = leave_text
        btn._hover_text = leave_text  # Le texte reste rouge même au hover
        btn._is_leave_button = True  # Marqueur pour identifier ce bouton

        # Bind enter/leave avec des fonctions spécifiques
        btn.bind("<Enter>", lambda e, b=btn: self._on_leave_button_enter(b))
        btn.bind("<Leave>", lambda e, b=btn: self._on_leave_button_leave(b))
        return btn

    def _on_leave_button_enter(self, btn):
        """Gestion du hover pour le bouton Leave"""
        btn._anim_target = 0.1
        self._start_leave_anim_loop(btn)

    def _on_leave_button_leave(self, btn):
        """Gestion de la sortie du hover pour le bouton Leave"""
        btn._anim_target = 0.0
        self._start_leave_anim_loop(btn)

    def _start_leave_anim_loop(self, btn):
        """Animation spécifique pour le bouton Leave"""
        # Cancel any running job
        if btn._anim_job is not None:
            try:
                self.after_cancel(btn._anim_job)
            except Exception:
                pass
            btn._anim_job = None

        # Single step move toward target
        def step():
            progress = btn._anim_progress
            target = btn._anim_target
            if math.isclose(progress, target, abs_tol=1e-3):
                btn._anim_progress = target
                btn._anim_job = None
                self._apply_leave_anim_state(btn)
                return

            step_delta = 0.7 / float(self._ANIM_STEPS)
            if progress < target:
                progress = min(target, progress + step_delta)
            else:
                progress = max(target, progress - step_delta)

            btn._anim_progress = progress
            self._apply_leave_anim_state(btn)
            # schedule next
            btn._anim_job = self.after(self._ANIM_INTERVAL_MS, step)

        # run first
        step()

    def _apply_leave_anim_state(self, btn):
        """Appliquer l'état d'animation pour le bouton Leave"""
        p = btn._anim_progress
        try:
            # Interpoler entre rouge clair et rouge hover
            bg = lerp_color(btn._inactive_bg, btn._hover_bg, p)
            btn.configure(fg_color=bg, text_color=btn._inactive_text)
            
            # L'icône reste noire (pas de changement d'icône pour Leave)
            # Mais on peut légèrement l'animer si souhaité
            step_index = 0  # Toujours noir pour Leave
            photo = self._get_blended_icon(btn.icon_base, step_index)
            if photo:
                btn.configure(image=photo)
        except Exception:
            logger.exception("Erreur application état animation bouton Leave")

    def _on_button_enter(self, btn):
        # If the button is active, we do a very subtle background highlight but do not force icon swap.
        if btn is self.active_button:
            # slightly lighten or keep active look (no icon blend)
            return

        # Set target progress to 1 (white icon)
        btn._anim_target = 0.1
        # Start animation loop
        self._start_anim_loop(btn)

    def _on_button_leave(self, btn):
        if btn is self.active_button:
            return
        btn._anim_target = 0.0
        self._start_anim_loop(btn)

    def _start_anim_loop(self, btn):
        # Cancel any running job
        if btn._anim_job is not None:
            try:
                self.after_cancel(btn._anim_job)
            except Exception:
                pass
            btn._anim_job = None

        # Single step move toward target
        def step():
            progress = btn._anim_progress
            target = btn._anim_target
            if math.isclose(progress, target, abs_tol=1e-3):
                btn._anim_progress = target
                btn._anim_job = None
                self._apply_anim_state(btn)
                return

            step_delta = 0.7 / float(self._ANIM_STEPS)
            if progress < target:
                progress = min(target, progress + step_delta)
            else:
                progress = max(target, progress - step_delta)

            btn._anim_progress = progress
            self._apply_anim_state(btn)
            # schedule next
            btn._anim_job = self.after(self._ANIM_INTERVAL_MS, step)

        # run first
        step()

    def _apply_anim_state(self, btn):
        """
        Apply animated background color and icon according to btn._anim_progress (0..1).
        If btn is active, icon must be white and background active color.
        """
        p = btn._anim_progress
        # background: interpolate between inactive_bg and hover_bg
        try:
            if btn is self.active_button:
                # Active: always active_bg and white icon
                btn.configure(fg_color=btn._active_bg, text_color=btn._active_text)
                # set icon to fully white
                white_img = self._get_blended_icon(btn.icon_base, self._ANIM_STEPS)
                if white_img:
                    btn.configure(image=white_img)
                return
            else:
                # interpolate bg between inactive and hover (very subtle)
                bg = lerp_color(btn._inactive_bg, btn._hover_bg, p)
                # text color slightly darkens when hovered: from inactive_text to active_text blend
                text_color = lerp_color(btn._inactive_text, btn._hover_text, p)  # Au lieu de _active_text
                btn.configure(fg_color=bg, text_color=text_color)

                # icon: pick nearest discrete blended image
                step_index = int(round(p * self._ANIM_STEPS))
                photo = self._get_blended_icon(btn.icon_base, step_index)
                if photo:
                    btn.configure(image=photo)
        except Exception:
            logger.exception("Erreur application état animation bouton")

    def menu_clicked(self, menu_name, button):
        if menu_name != "Leave" and button is not None:
            self.set_active_button(button)

        if self.on_menu_click:
            try:
                self.on_menu_click(menu_name)
            except Exception:
                logger.exception("Erreur dans le callback on_menu_click pour %s", menu_name)

    def set_active_button(self, button):
        # Reset previous active
        if self.active_button and self.active_button is not button:
            prev = self.active_button
            try:
                prev.configure(fg_color=prev._inactive_bg, text_color=prev._inactive_text)
                # set icon back to black
                photo_black = self._get_blended_icon(prev.icon_base, 0)
                if photo_black:
                    prev.configure(image=photo_black)
                prev._anim_progress = 0.0
                prev._anim_target = 0.0
                if prev._anim_job:
                    try:
                        self.after_cancel(prev._anim_job)
                    except Exception:
                        pass
                    prev._anim_job = None
            except Exception:
                logger.exception("Impossible de désactiver le bouton actif précédent")

        # Activate new button
        self.active_button = button
        if button:
            try:
                button.configure(fg_color=button._active_bg, text_color=button._active_text)
                photo_white = self._get_blended_icon(button.icon_base, self._ANIM_STEPS)
                if photo_white:
                    button.configure(image=photo_white)
                button._anim_progress = 1.0
                button._anim_target = 1.0
                # cancel any running anim job
                if button._anim_job:
                    try:
                        self.after_cancel(button._anim_job)
                    except Exception:
                        pass
                    button._anim_job = None
            except Exception:
                logger.exception("Impossible d'activer le bouton")