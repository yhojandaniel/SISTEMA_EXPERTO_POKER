# src/gui/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, QHBoxLayout, 
    QPushButton, QComboBox, QFrame, QRadioButton, QButtonGroup,
    QGridLayout, QDoubleSpinBox, QGroupBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont # <-- IMPORTACIÓN AÑADIDA
from src.gui.components import HandMatrixWidget
from src.data.card_definitions import POSITIONS
from src.core.expert_system import ExpertSystem
import config

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.expert_system = ExpertSystem()
        self.opponent_stat_inputs = {}
        
        self.setWindowTitle("Sistema Experto Híbrido de Poker")

        # --- TAMAÑO REDUCIDO: FUENTE GLOBAL ---
        app_font = QFont()
        app_font.setPointSize(9) # Establece la fuente base en 9pt
        self.setFont(app_font)
        # --- FIN DE CAMBIO ---

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout(central_widget)

        title_label = QLabel("Matriz de Recomendaciones Preflop")
        # --- TAMAÑO REDUCIDO ---
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.main_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.content_layout = QHBoxLayout()
        self.left_panel_layout = QVBoxLayout()
        top_controls_layout = QHBoxLayout()
        
        scenario_group = QGroupBox("1. Escenario GTO")
        scenario_layout = QVBoxLayout()
        # ... (código de pos_layout y action_layout sin cambios) ...
        pos_layout = QHBoxLayout()
        pos_layout.addWidget(QLabel("Tu Posición:"))
        self.position_combo = QComboBox()
        self.position_combo.addItems(POSITIONS)
        pos_layout.addWidget(self.position_combo)
        
        action_layout = QHBoxLayout()
        action_layout.addWidget(QLabel("Acción Villanos:"))
        self.action_combo = QComboBox()
        self.action_combo.addItems([
            "Nadie ha apostado (Limpia)",
            "Alguien subió (1 Raise)"
        ])
        action_layout.addWidget(self.action_combo)
        
        scenario_layout.addLayout(pos_layout)
        scenario_layout.addLayout(action_layout)
        scenario_group.setLayout(scenario_layout)
        top_controls_layout.addWidget(scenario_group)

        engine_group = QGroupBox("2. Motor de Inferencia")
        engine_layout = QVBoxLayout()
        # ... (código del grupo de motor sin cambios) ...
        self.button_group = QButtonGroup()
        self.rules_radio = QRadioButton("Motor de Reglas")
        self.gto_nn_radio = QRadioButton("IA Clon GTO")
        self.hybrid_radio = QRadioButton("IA Híbrida (Adaptativa)")
        self.rules_radio.setChecked(True)
        if not self.expert_system.gto_model: self.gto_nn_radio.setEnabled(False)
        if not self.expert_system.opponent_model: self.hybrid_radio.setEnabled(False)
        self.button_group.addButton(self.rules_radio)
        self.button_group.addButton(self.gto_nn_radio)
        self.button_group.addButton(self.hybrid_radio)
        self.rules_radio.toggled.connect(self.on_engine_changed)
        self.gto_nn_radio.toggled.connect(self.on_engine_changed)
        self.hybrid_radio.toggled.connect(self.on_engine_changed)
        engine_layout.addWidget(self.rules_radio)
        engine_layout.addWidget(self.gto_nn_radio)
        engine_layout.addWidget(self.hybrid_radio)
        engine_group.setLayout(engine_layout)
        top_controls_layout.addWidget(engine_group)
        
        self.run_button = QPushButton("Obtener\nRec.") # Texto acortado
        # --- TAMAÑO REDUCIDO ---
        self.run_button.setStyleSheet("font-size: 11px; padding: 8px; min-height: 45px;")
        self.run_button.clicked.connect(self.update_recommendation_matrix)
        top_controls_layout.addWidget(self.run_button, alignment=Qt.AlignmentFlag.AlignCenter)

        self.left_panel_layout.addLayout(top_controls_layout)

        self.opponent_panel = QGroupBox("3. Análisis de Oponente") # Título acortado
        opponent_layout = QGridLayout()
        # ... (código de opponent_layout sin cambios) ...
        row, col = 0, 0
        for feature in config.OPPONENT_FEATURES:
            label = QLabel(f"{feature.replace('_freq', '')}:")
            spin_box = QDoubleSpinBox()
            spin_box.setDecimals(2)
            spin_box.setSingleStep(0.01)
            spin_box.setRange(0.0, 1.0)
            spin_box.setValue(0.15)
            opponent_layout.addWidget(label, row, col * 2)
            opponent_layout.addWidget(spin_box, row, col * 2 + 1)
            self.opponent_stat_inputs[feature] = spin_box
            col += 1
            if col == 4:
                col = 0
                row += 1
        self.opponent_panel.setLayout(opponent_layout)
        self.left_panel_layout.addWidget(self.opponent_panel)
        self.opponent_panel.setEnabled(False)

        # --- Panel de Leyenda (TAMAÑO REDUCIDO) ---
        legend_group = QGroupBox("4. Leyenda de Acciones")
        legend_layout = QGridLayout()
        legend_layout.setSpacing(5) 

        # 1. RAISE (Verde)
        raise_color_box = QLabel()
        raise_color_box.setFixedSize(15, 15) # Reducido
        raise_color_box.setStyleSheet("background-color: #4CAF50; border: 1px solid gray; border-radius: 2px;")
        legend_layout.addWidget(raise_color_box, 0, 0)
        legend_layout.addWidget(QLabel("RAISE (Subir)"), 0, 1)

        # 2. CALL (Amarillo)
        call_color_box = QLabel()
        call_color_box.setFixedSize(15, 15) # Reducido
        call_color_box.setStyleSheet("background-color: #FFC107; border: 1px solid gray; border-radius: 2px;")
        legend_layout.addWidget(call_color_box, 1, 0)
        legend_layout.addWidget(QLabel("CALL (Igualar)"), 1, 1)

        # 3. FOLD (Color del tema)
        fold_color_box = QLabel()
        fold_color_box.setFixedSize(15, 15) # Reducido
        fold_color_box.setStyleSheet("border: 1px solid gray; border-radius: 2px;") 
        legend_layout.addWidget(fold_color_box, 2, 0)
        legend_layout.addWidget(QLabel("FOLD (Retirarse)"), 2, 1)

        legend_group.setLayout(legend_layout)
        self.left_panel_layout.addWidget(legend_group)
        # --- FIN DE CAMBIO ---

        self.left_panel_layout.addStretch()
        self.hand_matrix = HandMatrixWidget()

        self.content_layout.addLayout(self.left_panel_layout)
        self.content_layout.addWidget(self.hand_matrix)
        self.main_layout.addLayout(self.content_layout)
        
        self.update_recommendation_matrix()
        self.adjustSize() 

    def on_engine_changed(self):
        # ... (Función sin cambios) ...
        mode = 'RULES'
        enable_opponent_panel = False
        if self.gto_nn_radio.isChecked():
            mode = 'GTO_NN'
        elif self.hybrid_radio.isChecked():
            mode = 'HYBRID'
            enable_opponent_panel = True
        self.expert_system.set_mode(mode)
        self.opponent_panel.setEnabled(enable_opponent_panel)

    def _get_opponent_stats_from_gui(self) -> dict:
        # ... (Función sin cambios) ...
        stats = {}
        for feature, spin_box in self.opponent_stat_inputs.items():
            stats[feature] = spin_box.value()
        return stats

    def update_recommendation_matrix(self):
        # ... (Función sin cambios) ...
        selected_position = self.position_combo.currentText()
        selected_scenario = self.action_combo.currentText()
        opponent_stats = None
        if self.hybrid_radio.isChecked() and self.opponent_panel.isEnabled():
            opponent_stats = self._get_opponent_stats_from_gui()

        print(f"GUI: Solicitando matriz (Modo: {self.expert_system.mode})...")

        recommendation_matrix = self.expert_system.get_recommendation_matrix(
            position=selected_position,
            scenario_str=selected_scenario,
            opponent_stats=opponent_stats
        )
        self._update_matrix_colors(recommendation_matrix)

    def _update_matrix_colors(self, matrix: dict):
        # ... (Función sin cambios) ...
        for hand_text, recommendation in matrix.items():
            if recommendation == 'RAISE':
                color = '#4CAF50'
                self.hand_matrix.update_cell_color(hand_text, color)
            elif recommendation == 'CALL':
                color = '#FFC107'
                self.hand_matrix.update_cell_color(hand_text, color)
            else:
                self.hand_matrix.reset_cell_color(hand_text)