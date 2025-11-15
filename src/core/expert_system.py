# src/core/expert_system.py
import os
import numpy as np
import config
import joblib # Para cargar el scaler

from keras.models import load_model
from src.rules.preflop_rules import get_simple_recommendation
from src.data.card_definitions import get_all_hand_types, POSITIONS
from src.data.hand_rankings import get_hand_strength_rank
from src.data.dataset_manager import DataPreprocessor # Para el clon GTO

class ExpertSystem:
    """
    El cerebro central HÍBRIDO.
    Ahora carga 2 IAs:
    1. El clon GTO (para la base)
    2. El clasificador de oponentes (para el ajuste)
    """
    def __init__(self):
        self.mode = 'RULES' 
        
        # --- Carga del Modelo 1: Clon GTO ---
        self.gto_preprocessor = DataPreprocessor()
        self.gto_model = self._load_nn_model(
            config.NN_MODEL_PATH, 
            self.gto_preprocessor
        )
        
        # --- Carga del Modelo 2: Clasificador de Oponentes ---
        self.opponent_scaler = self._load_scaler()
        self.opponent_model = self._load_nn_model(
            os.path.join(config.MODELS_DIR, 'opponent_model_advanced.h5'),
            None # No necesita pre-calentamiento complejo
        )
        
        # Mapeo inverso para decodificar predicciones
        self.gto_reverse_map = {v: k for k, v in self.gto_preprocessor.actions_map.items()}
        self.opponent_reverse_map = {0: 'TAG', 1: 'LAG', 2: 'TP', 3: 'LP'}
        
        print(f"Sistema Experto Híbrido inicializado.")
        if not self.gto_model: print("¡ADVERTENCIA! Modelo GTO no cargado.")
        if not self.opponent_model: print("¡ADVERTENCIA! Modelo de Oponente no cargado.")

    def _load_nn_model(self, model_path, preprocessor_for_warmup):
        if not os.path.exists(model_path):
            print(f"Error: No se encontró el archivo del modelo en: {model_path}")
            return None
        try:
            model = load_model(model_path)
            # Pre-calentar el modelo GTO para evitar lag
            if preprocessor_for_warmup:
                print(f"Pre-calentando modelo: {model_path}")
                hand_vec, pos_vec, scen_vec = preprocessor_for_warmup.vectorize_input(
                    'AA', 'UTG', "Nadie ha apostado (Limpia)"
                )
                self._run_gto_prediction(model, hand_vec, pos_vec, scen_vec)
            print(f"Modelo cargado: {model_path}")
            return model
        except Exception as e:
            print(f"Error crítico al cargar {model_path}: {e}")
            return None

    def _load_scaler(self):
        scaler_path = os.path.join(config.MODELS_DIR, 'opponent_scaler.joblib')
        if not os.path.exists(scaler_path):
            print(f"Error: No se encontró el scaler en: {scaler_path}")
            return None
        try:
            scaler = joblib.load(scaler_path)
            print(f"Scaler cargado: {scaler_path}")
            return scaler
        except Exception as e:
            print(f"Error crítico al cargar scaler: {e}")
            return None

    def set_mode(self, mode: str):
        if mode == 'HYBRID' and (not self.gto_model or not self.opponent_model):
            print("Error: No se puede cambiar a modo Híbrido, faltan modelos.")
            return False
        self.mode = mode
        print(f"Modo del sistema experto cambiado a: {self.mode}")
        return True

    def get_recommendation_matrix(self, position: str, scenario_str: str, opponent_stats: dict = None) -> dict:
        """
        Función de orquestación principal.
        """
        if self.mode == 'RULES':
            actions_before = ['RAISE'] if scenario_str == "Alguien subió (1 Raise)" else []
            return self._get_matrix_from_rules(position, actions_before)
        
        elif self.mode == 'HYBRID' and opponent_stats:
            # ¡Aquí sucede la magia de la Fase 2!
            return self._get_matrix_from_hybrid(position, scenario_str, opponent_stats)
            
        elif self.mode == 'GTO_NN':
            # Modo IA (Clon GTO)
            return self._get_matrix_from_gto_nn(position, scenario_str)
        
        else:
            # Fallback a reglas si falta algo
            actions_before = ['RAISE'] if scenario_str == "Alguien subió (1 Raise)" else []
            return self._get_matrix_from_rules(position, actions_before)

    # --- MOTOR 1: REGLAS (Sin cambios) ---
    def _get_matrix_from_rules(self, position: str, actions_before: list) -> dict:
        # ... (código sin cambios) ...
        recommendation_matrix = {}
        all_hand_types = get_all_hand_types()
        for hand in all_hand_types:
            recommendation = get_simple_recommendation(
                hand_type=hand, position=position, actions_before=actions_before
            )
            recommendation_matrix[hand] = recommendation
        return recommendation_matrix

    # --- MOTOR 2: GTO-NN (Nuestro Clon) ---
    def _run_gto_prediction(self, model, hand_vec, pos_vec, scen_vec):
        X_hand = np.array([hand_vec])
        X_pos = np.array([pos_vec])
        X_scen = np.array([scen_vec])
        return model.predict(
            {'hand_input': X_hand, 'position_input': X_pos, 'scenario_input': X_scen},
            verbose=0
        )[0]
        
    def _get_matrix_from_gto_nn(self, position: str, scenario_str: str) -> dict:
        recommendation_matrix = {}
        all_hand_types = get_all_hand_types()
        for hand in all_hand_types:
            hand_vec, pos_vec, scen_vec = self.gto_preprocessor.vectorize_input(
                hand, position, scenario_str
            )
            prediction_probs = self._run_gto_prediction(self.gto_model, hand_vec, pos_vec, scen_vec)
            predicted_index = np.argmax(prediction_probs)
            action = self.gto_reverse_map[predicted_index]
            recommendation_matrix[hand] = action
        return recommendation_matrix

    # --- MOTOR 3: HÍBRIDO (¡NUEVO!) ---
    def _get_opponent_style(self, opponent_stats: dict) -> str:
        """Usa la IA 2 para clasificar al oponente."""
        if not self.opponent_model or not self.opponent_scaler:
            return "UNKNOWN"
            
        try:
            # 1. Convertir el dict de stats en el array ordenado
            features_array = [opponent_stats[feat] for feat in config.OPPONENT_FEATURES]
            # 2. Escalar los datos (debe ser un array 2D)
            X_scaled = self.opponent_scaler.transform([features_array])
            # 3. Predecir
            prediction_probs = self.opponent_model.predict(X_scaled, verbose=0)[0]
            predicted_index = np.argmax(prediction_probs)
            return self.opponent_reverse_map[predicted_index]
        except Exception as e:
            print(f"Error al predecir estilo de oponente: {e}")
            return "UNKNOWN"

    def _apply_exploitative_logic(self, gto_action: str, hand: str, opponent_style: str) -> str:
        """
        Implementación de la "Lógica de Ajuste"
        (Basado en las secciones 6.1.3 y 6.2.2 del informe)
        """
        # Si la IA no sabe, no ajustar.
        if opponent_style == "UNKNOWN":
            return gto_action

        # Regla 1: Ajustar contra "LAG" (Loose-Aggressive) [cite: 639-641]
        if opponent_style == 'LAG':
            # "Aumentar 4-bets", "Reducir folds"
            # Si el GTO dice "FOLD" con una mano decente (ej. 88, 99, AJo), 
            # lo ajustamos a "CALL".
            if gto_action == 'FOLD' and get_hand_strength_rank(hand) >= 4: # Tier 4+
                return 'CALL'
            # Si GTO dice "CALL" con una mano fuerte, lo ajustamos a "RAISE"
            if gto_action == 'CALL' and get_hand_strength_rank(hand) >= 6: # Tier 2+
                return 'RAISE'
                
        # Regla 2: Ajustar contra "TP" (Tight-Passive) [cite: 643-645]
        if opponent_style == 'TP':
            # "Aumentar steals"
            # (Esto es difícil de simular aquí, ya que es una acción de "open")
            # "Aprovechar fold equity"
            # Si GTO dice "CALL", lo convertimos en "RAISE" (bluff)
            if gto_action == 'CALL':
                return 'RAISE'

        # Regla 3: Ajustar contra "LP" (Loose-Passive) [cite: 646-648]
        if opponent_style == 'LP':
            # "Aumentar 3-bets"
            # Si GTO dice "CALL", lo ajustamos a "RAISE" por valor.
            if gto_action == 'CALL':
                return 'RAISE'
                
        # Regla 4: Ajustar contra "TAG" (Tight-Aggressive) [cite: 635-637]
        # "Ajustes mínimos", "Mantener GTO". No hacemos nada.
        
        # Fallback: Devolver la acción GTO si no hay ajuste
        return gto_action

    def _get_matrix_from_hybrid(self, position: str, scenario_str: str, opponent_stats: dict) -> dict:
        """
        El flujo de decisión Híbrido completo.
        """
        print(f"Calculando matriz HÍBRIDA...")
        
        # 1. Clasificar al oponente (solo una vez)
        opponent_style = self._get_opponent_style(opponent_stats)
        print(f"IA de Oponente detectó: {opponent_style}")
        
        # 2. Obtener la matriz GTO base (de nuestro Clon-NN)
        gto_matrix = self._get_matrix_from_gto_nn(position, scenario_str)
        
        hybrid_matrix = {}
        all_hand_types = get_all_hand_types()
        
        # 3. Aplicar la lógica de ajuste mano a mano
        for hand in all_hand_types:
            gto_action = gto_matrix[hand]
            
            # Aplicar la lógica de ajuste (Reglas 1-4)
            exploitative_action = self._apply_exploitative_logic(
                gto_action, hand, opponent_style
            )
            hybrid_matrix[hand] = exploitative_action
            
        return hybrid_matrix