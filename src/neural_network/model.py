# src/neural_network/model.py

# Importaciones de Keras (independientes)
from keras.models import Model
from keras.layers import Input, Dense, concatenate, Dropout
from keras.optimizers import Adam
import config # Importamos el config para el learning rate

def build_poker_nn(hand_types: int, positions: int, scenarios: int, output_actions: int) -> Model:
    """
    Construye la arquitectura de nuestro Perceptrón Multicapa (MLP).
    
    Args:
        hand_types (int): Número de tipos de manos (ej. 169)
        positions (int): Número de posiciones (ej. 6)
        scenarios (int): Número de escenarios de acción (ej. 2)
        output_actions (int): Número de acciones de salida (ej. 3)
        
    Returns:
        keras.models.Model: El modelo de Keras compilado.
    """
    
    # --- 1. Definición de las Capas de Entrada ---
    hand_input = Input(shape=(hand_types,), name='hand_input')
    position_input = Input(shape=(positions,), name='position_input')
    scenario_input = Input(shape=(scenarios,), name='scenario_input')

    # --- 2. Combinación de Entradas ---
    combined_inputs = concatenate([hand_input, position_input, scenario_input])

    # --- 3. Capas Ocultas (El "Perceptrón Multicapa") ---
    x = Dense(128, activation='relu')(combined_inputs)
    x = Dropout(0.3)(x) 
    x = Dense(64, activation='relu')(x)
    x = Dropout(0.3)(x)
    x = Dense(32, activation='relu')(x)

    # --- 4. Capa de Salida (CORREGIDA) ---
    # Añadimos el (x) al final para conectar la capa
    output_layer = Dense(output_actions, activation='softmax', name='output_action')(x)

    # --- 5. Creación y Compilación del Modelo ---
    model = Model(inputs=[hand_input, position_input, scenario_input], outputs=output_layer)
    
    model.compile(
        optimizer=Adam(learning_rate=config.NN_LEARNING_RATE),
        loss='categorical_crossentropy', 
        metrics=['accuracy']
    )
    
    return model