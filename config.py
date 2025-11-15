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