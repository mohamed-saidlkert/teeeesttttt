import customtkinter as ctk

class BarChart(ctk.CTkFrame):
    def __init__(self, parent, data, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.data = list(data.items()) if isinstance(data, dict) else data
        self.max_value = max(value for _, value in self.data) if self.data else 1
        
        self.canvas = ctk.CTkCanvas(
            self,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Dessiner après un court délai
        self.after(100, self._initial_draw)
        
        # Écouter les changements de taille
        self.bind("<Configure>", self._on_resize)
    
    def _initial_draw(self):
        """Premier dessin avec détection de taille"""
        self._redraw()
    
    def _on_resize(self, event=None):
        """Redessin lors du redimensionnement"""
        self._redraw()
    
    def _redraw(self):
        """Redessiner le graphique"""
        width = self.winfo_width()
        height = self.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        self.canvas.delete("all")
        self.draw_grid(width, height)
        self.draw_bars(width, height)
    
    def draw_grid(self, width, height):
        """Dessiner la grille avec dimensions dynamiques"""
        grid_color = "#E8E8E8"
        
        # Marges
        left_margin = 60
        right_margin = 40
        top_margin = 20
        bottom_margin = 60
        
        # Zone de dessin
        chart_height = height - top_margin - bottom_margin
        chart_width = width - left_margin - right_margin
        
        num_lines = self.max_value + 1
        
        for i in range(num_lines):
            y = top_margin + chart_height - (i * chart_height / self.max_value)
            
            # Ligne horizontale
            self.canvas.create_line(
                left_margin, y, 
                width - right_margin, y,
                fill=grid_color,
                width=1,
                dash=(2, 4)
            )
            
            # Valeur sur l'axe Y
            self.canvas.create_text(
                left_margin - 25, y,
                text=str(i),
                font=("Segoe UI", 9, "bold"),
                fill="#999999",
                anchor="e"
            )
    
    def draw_bars(self, width, height):
        """Dessiner les barres avec dimensions dynamiques"""
        if not self.data:
            return
        
        # Marges
        left_margin = 60
        right_margin = 40
        top_margin = 20
        bottom_margin = 60
        
        # Zone de dessin
        chart_height = height - top_margin - bottom_margin
        chart_width = width - left_margin - right_margin
        
        num_bars = len(self.data)
        spacing = chart_width / num_bars
        
        # Largeur de barre adaptative (max 50px)
        bar_width = min(50, spacing * 0.6)
        radius = min(8, bar_width / 5)
        
        for i, (label, value) in enumerate(self.data):
            # Hauteur de la barre
            bar_height = (value / self.max_value) * chart_height
            
            # Position
            x = left_margin + i * spacing + (spacing - bar_width) / 2
            y_top = top_margin + chart_height - bar_height
            y_bottom = top_margin + chart_height
            
            # Dessiner la barre
            self.draw_rounded_rect(
                x=x,
                y=y_top,
                width=bar_width,
                height=bar_height,
                radius=radius,
                color="#4081F5"
            )
            
            # Label sous la barre
            label_y = y_bottom + 15
            
            # Si le label est trop long, le découper
            display_label = label
            if len(label) > 10:
                display_label = label[:9] + "..."
            
            self.canvas.create_text(
                x + bar_width / 2,
                label_y,
                text=display_label,
                font=("Segoe UI", 9, "bold"),
                fill="#888888",
                angle=0
            )
    
    def draw_rounded_rect(self, x, y, width, height, radius, color):
        """Dessiner un rectangle arrondi"""
        if height < 1:
            return
        
        # Ajuster le radius si nécessaire
        radius = min(radius, width / 2, height / 2)
        
        if radius < 1:
            # Rectangle simple si trop petit
            self.canvas.create_rectangle(
                x, y, x + width, y + height,
                fill=color, outline=color
            )
            return
        
        # Coins arrondis (haut)
        self.canvas.create_arc(
            x, y, x + 2*radius, y + 2*radius,
            start=90, extent=90, fill=color, outline=color
        )
        self.canvas.create_arc(
            x + width - 2*radius, y, x + width, y + 2*radius,
            start=0, extent=90, fill=color, outline=color
        )
        
        # Coins arrondis (bas)
        self.canvas.create_arc(
            x, y + height - 2*radius, x + 2*radius, y + height,
            start=180, extent=90, fill=color, outline=color
        )
        self.canvas.create_arc(
            x + width - 2*radius, y + height - 2*radius, x + width, y + height,
            start=270, extent=90, fill=color, outline=color
        )
        
        # Rectangles de remplissage
        self.canvas.create_rectangle(
            x + radius, y, x + width - radius, y + height,
            fill=color, outline=color
        )
        self.canvas.create_rectangle(
            x, y + radius, x + width, y + height - radius,
            fill=color, outline=color
        )


# Test standalone
if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    root = ctk.CTk()
    root.geometry("900x600")
    root.title("Bar Chart Test")
    
    container = ctk.CTkFrame(root, fg_color="white")
    container.pack(fill="both", expand=True, padx=40, pady=40)
    
    data = {
        "Computers": 2,
        "Routers": 5,
        "Screens": 4,
        "Accessories": 7,
        "Phones": 1,
        "Servers": 3,
        "Printers": 2
    }
    
    chart = BarChart(container, data)
    chart.pack(fill="both", expand=True)
    
    root.mainloop()