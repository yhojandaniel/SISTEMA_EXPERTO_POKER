# src/gui/components.py
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.data.card_definitions import RANKS

class HandMatrixWidget(QWidget):
    """
    Versión COMPACTA de la matriz de 13x13.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(2)
        self.hand_labels = {}
        
        # Estilo base compacto
        self.base_cell_style = "border: 1px solid gray; border-radius: 2px;"
        
        self.init_ui()

    def init_ui(self):
        ordered_ranks = sorted(RANKS, key=lambda r: RANKS.index(r), reverse=True)
        
        # --- TAMAÑO REDUCIDO ---
        cell_font = QFont("Arial", 8) # Fuente más pequeña

        for r1_idx, rank1 in enumerate(ordered_ranks):
            for r2_idx, rank2 in enumerate(ordered_ranks):
                # ... (Lógica de hand_text sin cambios) ...
                if r1_idx == r2_idx: hand_text = f"{rank1}{rank2}"
                elif r1_idx < r2_idx: hand_text = f"{rank2}{rank1}s"
                else: hand_text = f"{rank2}{rank1}o"
                
                cell_label = QLabel(hand_text)
                # --- TAMAÑO REDUCIDO ---
                cell_label.setFixedSize(30, 30) # Celdas más pequeñas
                
                cell_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cell_label.setFont(cell_font)
                cell_label.setStyleSheet(self.base_cell_style)
                
                self.grid_layout.addWidget(cell_label, r1_idx, r2_idx)
                self.hand_labels[hand_text] = cell_label

        self.setLayout(self.grid_layout)

    def update_cell_color(self, hand: str, color_hex: str):
        if hand in self.hand_labels:
            style = f"""
                background-color: {color_hex};
                {self.base_cell_style}
            """
            self.hand_labels[hand].setStyleSheet(style)

    def reset_cell_color(self, hand: str):
        if hand in self.hand_labels:
            self.hand_labels[hand].setStyleSheet(self.base_cell_style)
            
    def reset_all_colors(self):
        for hand in self.hand_labels:
            self.reset_cell_color(hand)