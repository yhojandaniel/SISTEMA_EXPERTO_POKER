# src/gui/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, QHBoxLayout, 
    QPushButton, QComboBox, QFrame, QRadioButton, QButtonGroup
)
from PyQt6.QtCore import Qt
from src.gui.components import HandMatrixWidget
from src.data.card_definitions import POSITIONS
from src.core.expert_system import ExpertSystem

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.expert_system = ExpertSystem()
        
        self.setWindowTitle("Sistema Experto Híbrido de Poker")
        self.setGeometry(100, 100, 800, 750) # Un poco más alto

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)

        title_label = QLabel("Matriz de Recomendaciones Preflop")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.main_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # --- 1. Layout de Controles ---
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(20)

        # 1.1 Controles de Escenario
        scenario_layout = QVBoxLayout()
        pos_layout = QHBoxLayout()
        pos_layout.addWidget(QLabel("1. Tu Posición:"))
        self.position_combo = QComboBox()
        self.position_combo.addItems(POSITIONS)
        pos_layout.addWidget(self.position_combo)
        
        action_layout = QHBoxLayout()
        action_layout.addWidget(QLabel("2. Acción Villanos:"))
        self.action_combo = QComboBox()
        self.action_combo.addItems([
            "Nadie ha apostado (Limpia)",
            "Alguien subió (1 Raise)"
        ])
        action_layout.addWidget(self.action_combo)
        
        scenario_layout.addLayout(pos_layout)
        scenario_layout.addLayout(action_layout)
        controls_layout.addLayout(scenario_layout)

        # --- 2. ¡NUEVO: Selector de Motor! ---
        engine_layout = QVBoxLayout()
        engine_layout.addWidget(QLabel("3. Motor de Inferencia:"))
        self.button_group = QButtonGroup()
        
        self.rules_radio = QRadioButton("Motor de Reglas")
        self.rules_radio.setChecked(True) # Por defecto
        self.nn_radio = QRadioButton("Red Neuronal (IA)")
        
        # Deshabilitar el botón de NN si el modelo no cargó
        if self.expert_system.nn_model is None:
            self.nn_radio.setEnabled(False)
            self.nn_radio.setText("Red Neuronal (No disponible)")

        self.button_group.addButton(self.rules_radio)
        self.button_group.addButton(self.nn_radio)
        
        # Conectamos los botones
        self.rules_radio.toggled.connect(self.on_engine_changed)
        self.nn_radio.toggled.connect(self.on_engine_changed)

        engine_layout.addWidget(self.rules_radio)
        engine_layout.addWidget(self.nn_radio)
        controls_layout.addLayout(engine_layout)

        # 3. Botón de "Go"
        self.run_button = QPushButton("Obtener\nRecomendación")
        self.run_button.setStyleSheet("font-size: 14px; padding: 5px;")
        self.run_button.clicked.connect(self.update_recommendation_matrix)
        controls_layout.addWidget(self.run_button, alignment=Qt.AlignmentFlag.AlignCenter)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)

        self.main_layout.addLayout(controls_layout)
        self.main_layout.addWidget(separator)
        
        self.hand_matrix = HandMatrixWidget()
        self.main_layout.addWidget(self.hand_matrix)
        
        self.on_engine_changed() # Settear el modo inicial
        self.update_recommendation_matrix() # Cargar la primera matriz

    def on_engine_changed(self):
        """Llamado cuando el usuario cambia el RadioButton del motor."""
        if self.rules_radio.isChecked():
            self.expert_system.set_mode('RULES')
        elif self.nn_radio.isChecked():
            self.expert_system.set_mode('NEURAL_NETWORK')

    # --- FUNCIÓN CENTRAL REFACTORIZADA ---
    def update_recommendation_matrix(self):
        """
        La GUI ya NO calcula nada. Delega el trabajo al sistema experto.
        """
        # 1. Obtener los inputs (ahora pasamos el string)
        selected_position = self.position_combo.currentText()
        selected_scenario = self.action_combo.currentText() # ¡Cambio clave!

        print(f"GUI: Solicitando matriz (Modo: {self.expert_system.mode})...")

        # 2. DELEGAR el cálculo al "core"
        recommendation_matrix = self.expert_system.get_recommendation_matrix(
            position=selected_position,
            scenario_str=selected_scenario # Pasamos el string
        )
        
        # 3. Mostrar los resultados
        self._update_matrix_colors(recommendation_matrix)

    def _update_matrix_colors(self, matrix: dict):
        # ... (Esta función no cambia) ...
        for hand_text, recommendation in matrix.items():
            color = '#f0f0f0' # Gris/Fold por defecto
            if recommendation == 'RAISE':
                color = '#aaffaa' # Verde
            elif recommendation == 'CALL':
                color = '#ffffaa' # Amarillo
            
            self.hand_matrix.update_cell_color(hand_text, color)