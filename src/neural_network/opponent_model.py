# src/neural_network/opponent_model.py
from keras.models import Model
from keras.layers import Input, Dense, Dropout
from keras.optimizers import Adam
import config

def build_opponent_nn(num_features: int, num_classes: int) -> Model:
    """
    Construye la arquitectura de la Red Neuronal (MLP)
    para clasificar los estilos de los oponentes.
    (Basado en la sección 5.1 del informe)
    """
    
    # Capa de entrada: Ahora 17 características
    input_layer = Input(shape=(num_features,), name='features_input')
    
    # [cite_start]Capa oculta: 24 neuronas con ReLU y Dropout [cite: 481-484]
    x = Dense(24, activation='relu')(input_layer)
    x = Dropout(0.2)(x) # 20% Dropout
    
    # [cite_start]Capa de salida: 4 neuronas (1 por clase) con Softmax [cite: 485-487]
    output_layer = Dense(num_classes, activation='softmax', name='style_output')
    
    # Conectar la capa de salida
    output_layer = output_layer(x)
    
    model = Model(inputs=input_layer, outputs=output_layer)
    
    # Compilar el modelo
    model.compile(
        optimizer=Adam(learning_rate=config.NN_LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model