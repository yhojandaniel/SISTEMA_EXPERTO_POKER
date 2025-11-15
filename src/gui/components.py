# src/gui/components.py
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.data.card_definitions import RANKS

class HandMatrixWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(2)
        self.hand_labels = {}
        
        # --- NUEVO: Estilo base reutilizable ---
        self.base_cell_style = "border: 1px solid black; border-radius: 3px;"
        
        self.init_ui()

    def init_ui(self):
        ordered_ranks = sorted(RANKS, key=lambda r: RANKS.index(r), reverse=True)
        cell_font = QFont("Arial", 10)

        for r1_idx, rank1 in enumerate(ordered_ranks):
            for r2_idx, rank2 in enumerate(ordered_ranks):
                # ... (Lógica para crear hand_text sin cambios) ...
                if r1_idx == r2_idx: hand_text = f"{rank1}{rank2}"
                elif r1_idx < r2_idx: hand_text = f"{rank2}{rank1}s"
                else: hand_text = f"{rank2}{rank1}o"
                
                cell_label = QLabel(hand_text)
                cell_label.setFixedSize(40, 40)
                cell_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cell_label.setFont(cell_font)
                
                # Usamos el estilo base
                cell_label.setStyleSheet(f"background-color: white; {self.base_cell_style}")
                
                self.grid_layout.addWidget(cell_label, r1_idx, r2_idx)
                self.hand_labels[hand_text] = cell_label

        self.setLayout(self.grid_layout)

    def update_cell_color(self, hand: str, color: str):
        """
        Cambia el color de fondo de una celda, reutilizando el estilo base.
        """
        if hand in self.hand_labels:
            # Ahora solo actualizamos el color, pero mantenemos el resto del estilo
            self.hand_labels[hand].setStyleSheet(
                f"background-color: {color}; {self.base_cell_style}"
            )
            
    def reset_all_colors(self, default_color="white"):
        for hand in self.hand_labels:
            self.update_cell_color(hand, default_color)