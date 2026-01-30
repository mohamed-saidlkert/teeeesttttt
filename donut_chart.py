import customtkinter as ctk
import math

class DonutChart(ctk.CTkFrame):
    def __init__(self, parent, data, center_text="TOTAL", **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.data = data  # Format: [(label, value, color), ...]
        self.center_text = center_text
        
        # Paramètres du donut (initiaux)
        self.center_x = 225
        self.center_y = 225
        self.outer_radius = 120
        self.inner_radius = 80
        
        # Pour le hover
        self.segment_ids = {}  # Mapping: canvas_id -> segment_info
        self.hovered_segment = None
        
        self.canvas = ctk.CTkCanvas(
            self,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Bind les événements de souris
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        
        # Dessiner après un court délai pour que le canvas ait une taille
        self.after(100, self._initial_draw)
        
        # Puis écouter les changements de taille
        self.bind("<Configure>", self._on_resize)
        
    def _initial_draw(self):
        """Premier dessin avec détection de taille"""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width > 1 and height > 1:
            self._update_dimensions(width, height)
        
        self.draw_donut()
        self.draw_center_text()
        
    def _on_resize(self, event=None):
        """Redessin lors du redimensionnement"""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width > 1 and height > 1:
            self._update_dimensions(width, height)
            self.canvas.delete("all")
            self.segment_ids = {}
            self.draw_donut()
            self.draw_center_text()
    
    def _update_dimensions(self, width, height):
        """Mettre à jour les dimensions du donut"""
        self.center_x = width / 2
        self.center_y = height / 2
        
        # Ajuster les rayons en fonction de la taille
        min_dim = min(width, height)
        self.outer_radius = min_dim * 0.50
        self.inner_radius = min_dim * 0.35
    
    def draw_donut(self):
        """Dessiner l'anneau du donut"""
        active_data = [(label, value, color) for label, value, color in self.data if value > 0]
        
        if not active_data:
            return
        
        total = sum(value for _, value, _ in active_data)
        
        start_angle = 90  # Commence en haut
        gap_angle = 5  # Espace entre segments
        
        self.segment_ids = {}  # Réinitialiser
        
        for label, value, color in active_data:
            extent = (value / total * 360) - gap_angle
            
            # Dessiner le segment et récupérer ses IDs canvas
            polygon_ids = self.draw_donut_segment(start_angle, extent, color)
            
            # Stocker les infos pour chaque ID de polygone
            segment_info = {
                'label': label,
                'value': value,
                'color': color
            }
            
            for poly_id in polygon_ids:
                self.segment_ids[poly_id] = segment_info
            
            start_angle += extent + gap_angle
        
        # Cercle blanc au centre pour créer l'effet donut
        self.canvas.create_oval(
            self.center_x - self.inner_radius,
            self.center_y - self.inner_radius,
            self.center_x + self.inner_radius,
            self.center_y + self.inner_radius,
            fill="white",
            outline="white",
            width=0,
            tags="center_circle"
        )
    
    def draw_donut_segment(self, start_angle, extent, color):
        """Dessiner un segment du donut et retourner les IDs canvas"""
        start_rad = math.radians(start_angle)
        end_rad = math.radians(start_angle + extent)
        
        points = []
        num_points = max(int(abs(extent)), 20)
        
        # Points extérieurs (arc extérieur)
        for i in range(num_points + 1):
            angle = start_rad + (end_rad - start_rad) * i / num_points
            x = self.center_x + self.outer_radius * math.cos(angle)
            y = self.center_y - self.outer_radius * math.sin(angle)
            points.append((x, y))
        
        # Points intérieurs (arc intérieur) - en sens inverse
        for i in range(num_points, -1, -1):
            angle = start_rad + (end_rad - start_rad) * i / num_points
            x = self.center_x + self.inner_radius * math.cos(angle)
            y = self.center_y - self.inner_radius * math.sin(angle)
            points.append((x, y))
        
        # Dessiner le polygone
        poly_id = self.canvas.create_polygon(
            points,
            fill=color,
            outline=color,
            smooth=True,
            width=0,
            tags="segment"
        )
        
        return [poly_id]
    
    def draw_center_text(self, label=None, value=None):
        """Dessiner le texte au centre du donut"""
        # Supprimer l'ancien texte
        self.canvas.delete("center_text")
        
        if label is None and value is None:
            # Afficher le total
            total = sum(val for _, val, _ in self.data if val > 0)
            
            # Nombre total
            self.canvas.create_text(
                self.center_x,
                self.center_y - 20,
                text=str(total),
                font=("Segoe UI", 56, "bold"),
                fill="#1E293B",
                tags="center_text"
            )
            
            # Label
            self.canvas.create_text(
                self.center_x,
                self.center_y + 30,
                text=self.center_text,
                font=("Segoe UI", 12, "bold"),
                fill="#9CA3AF",
                tags="center_text"
            )
        else:
            # Afficher les infos du segment hover
            # Valeur
            self.canvas.create_text(
                self.center_x,
                self.center_y - 20,
                text=str(value),
                font=("Segoe UI", 56, "bold"),
                fill="#1E293B",
                tags="center_text"
            )
            
            # Label
            self.canvas.create_text(
                self.center_x,
                self.center_y + 30,
                text=label,
                font=("Segoe UI", 12, "bold"),
                fill="#9CA3AF",
                tags="center_text"
            )
    
    def _on_mouse_move(self, event):
        """Gérer le mouvement de la souris"""
        # Trouver TOUS les éléments qui se chevauchent avec le point du curseur
        overlapping = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)

        # Chercher si un des éléments est un segment
        segment_found = None
        for item_id in overlapping:
            if item_id in self.segment_ids:
                segment_found = self.segment_ids[item_id]
                break
            
        if segment_found:
            # On est vraiment SUR un segment
            self.canvas.config(cursor="hand2")
            if self.hovered_segment != segment_found:
                self.hovered_segment = segment_found
                self.draw_center_text(segment_found['label'], segment_found['value'])
        else:
            # On n'est sur aucun segment
            if self.hovered_segment is not None:
                self.hovered_segment = None
                self.draw_center_text()

    def _on_mouse_leave(self, event):
        """Quand la souris quitte le canvas"""
        if self.hovered_segment is not None:
            self.hovered_segment = None
            self.draw_center_text()


# Test standalone
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    root = ctk.CTk()
    root.geometry("600x600")
    root.title("Donut Chart Test")
    
    # Container pour centrer le chart
    container = ctk.CTkFrame(root, fg_color="white")
    container.pack(fill="both", expand=True, padx=40, pady=40)
    
    data = [
        ("ACTIVE", 4, "#10B981"),
        ("AVAILABLE", 10, "#3B82F6"),
        ("MAINTENANCE", 2, "#F59E0B"),
        ("RETIRED", 7, "#EF4444")
    ]
    
    chart = DonutChart(container, data, center_text="GLOBAL ITEMS")
    chart.pack(fill="both", expand=True)
    
    root.mainloop()