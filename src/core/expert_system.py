# src/core/expert_system.py
import os
import numpy as np
import config

# --- Importaciones de Keras y Módulos ---
from keras.models import load_model
from src.rules.preflop_rules import get_simple_recommendation
from src.data.card_definitions import get_all_hand_types, POSITIONS
from src.data.dataset_manager import DataPreprocessor

class ExpertSystem:
    """
    Controlador central híbrido.
    """
    def __init__(self):
        self.mode = 'RULES'
        self.preprocessor = DataPreprocessor()
        self.nn_model = self._load_nn_model() # Se llama aquí
        
        if self.nn_model:
            print(f"Sistema Experto inicializado. Modo: {self.mode}. Modelo NN cargado.")
        else:
            print(f"Sistema Experto inicializado. Modo: {self.mode}. ¡Modelo NN NO encontrado!")

    # --- FUNCIÓN CORREGIDA ---
    def _load_nn_model(self):
        """Intenta cargar el modelo .h5 entrenado."""
        if not os.path.exists(config.NN_MODEL_PATH):
            print(f"Error: No se encontró el archivo del modelo en: {config.NN_MODEL_PATH}")
            return None
            
        try:
            # 1. Cargar el modelo
            model = load_model(config.NN_MODEL_PATH)
            
            # 2. Realizar una predicción "ficticia" (pre-calentamiento)
            #    Lo hacemos localmente para evitar el problema de "huevo y gallina"
            print("Pre-calentando el modelo de Keras...")
            hand_vec, pos_vec, scen_vec = self.preprocessor.vectorize_input(
                'AA', 'UTG', "Nadie ha apostado (Limpia)"
            )
            X_hand = np.array([hand_vec])
            X_pos = np.array([pos_vec])
            X_scen = np.array([scen_vec])
            
            model.predict(
                {'hand_input': X_hand, 'position_input': X_pos, 'scenario_input': X_scen},
                verbose=0
            )
            print("Modelo cargado y pre-calentado.")
            return model # Devolver el modelo cargado
            
        except Exception as e:
            # Esta es la otra causa probable
            print("="*50)
            print(f"¡ERROR CRÍTICO AL CARGAR EL MODELO KERAS!")
            print(f"Error: {e}")
            print("Esto a menudo se debe a que falta la biblioteca 'h5py'.")
            print("Intenta ejecutar: pip install h5py")
            print("="*50)
            return None
    
    def set_mode(self, mode: str):
        # ... (Función sin cambios) ...
        if mode == 'NEURAL_NETWORK' and self.nn_model is None:
            print("Error: No se puede cambiar a modo NN, modelo no cargado.")
            return False
        self.mode = mode
        print(f"Modo del sistema experto cambiado a: {self.mode}")
        return True

    def get_recommendation_matrix(self, position: str, scenario_str: str) -> dict:
        # ... (Función sin cambios) ...
        if self.mode == 'RULES':
            actions_before = []
            if scenario_str == "Alguien subió (1 Raise)":
                actions_before = ['RAISE']
            return self._get_matrix_from_rules(position, actions_before)
        elif self.mode == 'NEURAL_NETWORK':
            return self._get_matrix_from_nn(position, scenario_str)
        else:
            raise ValueError(f"Modo desconocido: {self.mode}")

    def _get_matrix_from_rules(self, position: str, actions_before: list) -> dict:
        # ... (Función sin cambios) ...
        recommendation_matrix = {}
        all_hand_types = get_all_hand_types()
        for hand in all_hand_types:
            recommendation = get_simple_recommendation(
                hand_type=hand,
                position=position,
                actions_before=actions_before
            )
            recommendation_matrix[hand] = recommendation
        return recommendation_matrix

    def _get_matrix_from_nn(self, position: str, scenario_str: str) -> dict:
        # ... (Función sin cambios) ...
        print(f"Calculando matriz con Red Neuronal... (Pos: {position}, Scen: {scenario_str})")
        recommendation_matrix = {}
        all_hand_types = get_all_hand_types()
        reverse_actions_map = {v: k for k, v in self.preprocessor.actions_map.items()}
        
        for hand in all_hand_types:
            hand_vec, pos_vec, scen_vec = self.preprocessor.vectorize_input(
                hand, position, scenario_str
            )
            X_hand = np.array([hand_vec])
            X_pos = np.array([pos_vec])
            X_scen = np.array([scen_vec])
            
            prediction_probs = self.nn_model.predict(
                {'hand_input': X_hand, 'position_input': X_pos, 'scenario_input': X_scen},
                verbose=0
            )[0]
            
            predicted_index = np.argmax(prediction_probs)
            action = reverse_actions_map[predicted_index]
            recommendation_matrix[hand] = action
            
        return recommendation_matrix

    def _predict_action(self, hand, position, scenario_str):
        # ... (Función sin cambios, ¡pero ahora no se usa en el init!) ...
        hand_vec, pos_vec, scen_vec = self.preprocessor.vectorize_input(hand, position, scenario_str)
        X_hand = np.array([hand_vec])
        X_pos = np.array([pos_vec])
        X_scen = np.array([scen_vec])
        return self.nn_model.predict(
            {'hand_input': X_hand, 'position_input': X_pos, 'scenario_input': X_scen},
            verbose=0
        )