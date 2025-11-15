# config.py

# Rutas de archivos
DATA_DIR = "data/"
MODELS_DIR = "models/"
PREFLOP_DATA_FILE = DATA_DIR + "preflop_data.csv"
NN_MODEL_PATH = MODELS_DIR + "nn_model.h5"

# Parámetros de la red neuronal (inicialmente placeholders)
NN_EPOCHS = 10
NN_BATCH_SIZE = 32
NN_LEARNING_RATE = 0.001

# --- NUEVO: Configuración de la Arquitectura de la NN ---
# Estas constantes ahora se inyectan en el constructor del modelo
# en lugar de estar "quemadas" dentro de él.
NN_HAND_TYPES = 169          # 13x13 tipos de manos
NN_POSITIONS = 6             # 6 posiciones (SB, BB, UTG, MP, CO, BTN)
NN_ACTION_SCENARIOS = 2      # 2 escenarios (Limpia, 1 Raise) - Ajustable
NN_OUTPUT_ACTIONS = 3        # 3 acciones (FOLD, CALL, RAISE)

# --- NUEVO: Configuración de la IA de Oponentes (Fase 2) ---
OPPONENT_FEATURES = [
    'utg_open_freq', 'mp_open_freq', 'co_open_freq', 'btn_open_freq', 'sb_open_freq',
    'utg_3bet_freq', 'mp_3bet_freq', 'co_3bet_freq', 'btn_3bet_freq', 'sb_3bet_freq', 'bb_3bet_freq',
    'utg_call_vs_open_freq', 'mp_call_vs_open_freq', 'co_call_vs_open_freq', 
    'btn_call_vs_open_freq', 'sb_call_vs_open_freq', 'bb_call_vs_open_freq'
]
OPPONENT_NUM_CLASSES = 4 # (TAG, LAG, TP, LP)