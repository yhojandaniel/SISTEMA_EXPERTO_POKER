# src/data/dataset_manager.py
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from keras.utils import to_categorical # <--- Importación de Keras (¡corregida!)

# Importamos nuestras definiciones y el motor de reglas
from src.data.card_definitions import get_all_hand_types, POSITIONS
from src.rules.preflop_rules import get_simple_recommendation
import config 

class DataPreprocessor:
    """
    Se encarga de la "vectorización" (Texto a Vectores One-Hot).
    """
    def __init__(self):
        self.hand_map = {hand: i for i, hand in enumerate(get_all_hand_types())}
        self.pos_map = {pos: i for i, pos in enumerate(POSITIONS)}
        self.scenarios_map = {
            "Nadie ha apostado (Limpia)": 0,
            "Alguien subió (1 Raise)": 1
        }
        assert len(self.scenarios_map) == config.NN_ACTION_SCENARIOS
        
        self.actions_map = {"FOLD": 0, "CALL": 1, "RAISE": 2}
        assert len(self.actions_map) == config.NN_OUTPUT_ACTIONS
        
        self.num_hands = config.NN_HAND_TYPES
        self.num_positions = config.NN_POSITIONS
        self.num_scenarios = config.NN_ACTION_SCENARIOS
        self.num_actions = config.NN_OUTPUT_ACTIONS

    def vectorize_input(self, hand: str, position: str, scenario_str: str):
        hand_idx = self.hand_map.get(hand, 0)
        pos_idx = self.pos_map.get(position, 0)
        scenario_idx = self.scenarios_map.get(scenario_str, 0)
        
        hand_vec = to_categorical([hand_idx], num_classes=self.num_hands)[0]
        pos_vec = to_categorical([pos_idx], num_classes=self.num_positions)[0]
        scenario_vec = to_categorical([scenario_idx], num_classes=self.num_scenarios)[0]
        
        return hand_vec, pos_vec, scenario_vec

    def vectorize_output(self, action: str):
        action_idx = self.actions_map.get(action, 0)
        action_vec = to_categorical([action_idx], num_classes=self.num_actions)[0]
        return action_vec

def generate_synthetic_dataset() -> pd.DataFrame:
    print("Generando dataset sintético...")
    data = []
    all_hands = get_all_hand_types()
    all_positions = POSITIONS
    scenarios = [
        ("Nadie ha apostado (Limpia)", []),
        ("Alguien subió (1 Raise)", ["RAISE"])
    ]
    
    for hand in all_hands:
        for position in all_positions:
            for scenario_str, actions_before in scenarios:
                recommendation = get_simple_recommendation(
                    hand_type=hand,
                    position=position,
                    actions_before=actions_before
                )
                data.append([hand, position, scenario_str, recommendation])
                
    df = pd.DataFrame(data, columns=['hand', 'position', 'scenario', 'action'])
    print(f"Dataset sintético generado con {len(df)} ejemplos.")
    return df

# --- ESTA ES LA FUNCIÓN CORREGIDA ---
def load_and_prepare_data(preprocessor: DataPreprocessor, test_size=0.2):
    """
    Función principal que carga, vectoriza y divide los datos.
    Devuelve 4 items: (X_train, X_val, y_train, y_val)
    """
    df = generate_synthetic_dataset()
    
    # Inicializar contenedores
    X_hands = np.zeros((len(df), preprocessor.num_hands))
    X_positions = np.zeros((len(df), preprocessor.num_positions))
    X_scenarios = np.zeros((len(df), preprocessor.num_scenarios))
    y_actions = np.zeros((len(df), preprocessor.num_actions))
    
    # Vectorizar
    for i, row in df.iterrows():
        h_vec, p_vec, s_vec = preprocessor.vectorize_input(
            row['hand'], row['position'], row['scenario']
        )
        a_vec = preprocessor.vectorize_output(row['action'])
        X_hands[i], X_positions[i], X_scenarios[i] = h_vec, p_vec, s_vec
        y_actions[i] = a_vec
        
    # Dividir en Entrenamiento y Validación (Syllabus 5.9)
    # ¡AQUÍ CAPTURAMOS LOS 8 ITEMS!
    X_train_hands, X_val_hands, \
    X_train_pos, X_val_pos, \
    X_train_scen, X_val_scen, \
    y_train, y_val = train_test_split(
        X_hands, X_positions, X_scenarios, 
        y_actions, test_size=test_size, random_state=42
    )
    
    # EMPAQUETAMOS los 6 arrays de 'X' en 2 diccionarios
    X_train = {
        'hand_input': X_train_hands,
        'position_input': X_train_pos,
        'scenario_input': X_train_scen
    }
    X_val = {
        'hand_input': X_val_hands,
        'position_input': X_val_pos,
        'scenario_input': X_val_scen
    }
    
    # RETORNAMOS LOS 4 ITEMS ESPERADOS
    return X_train, X_val, y_train, y_val