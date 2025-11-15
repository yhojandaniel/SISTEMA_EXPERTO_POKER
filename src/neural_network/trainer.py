# src/neural_network/trainer.py
import os
import pandas as pd
import config 

# Importaciones de Keras (independientes)
from keras.models import Model
from keras.callbacks import ModelCheckpoint, EarlyStopping

# Nuestros módulos de proyecto
from src.data.dataset_manager import DataPreprocessor, load_and_prepare_data
from src.neural_network.model import build_poker_nn

def train_model():
    """
    Script principal para entrenar el modelo de red neuronal.
    """
    print("--- Proceso de Entrenamiento del Sistema Experto ---")
    
    # --- 1. Preparar Datos ---
    print("\n[PASO 1/5] Cargando y preparando datos...")
    preprocessor = DataPreprocessor()
    # Esta línea ahora recibirá los 4 items correctamente
    X_train, X_val, y_train, y_val = load_and_prepare_data(preprocessor)
    print(f"Datos cargados: {len(y_train)} ejemplos de entrenamiento.")
    print(f"Datos de validación: {len(y_val)} ejemplos.")

    # --- 2. Construir Modelo ---
    print("\n[PASO 2/5] Construyendo arquitectura de la Red Neuronal...")
    model = build_poker_nn(
        hand_types=config.NN_HAND_TYPES,
        positions=config.NN_POSITIONS,
        scenarios=config.NN_ACTION_SCENARIOS,
        output_actions=config.NN_OUTPUT_ACTIONS
    )
    model.summary() 

    # --- 3. Configurar Callbacks ---
    print("\n[PASO 3/5] Configurando Callbacks (Monitores de entrenamiento)...")
    
    os.makedirs(config.MODELS_DIR, exist_ok=True)
    
    model_checkpoint = ModelCheckpoint(
        filepath=config.NN_MODEL_PATH,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )
    
    early_stopping = EarlyStopping(
        monitor='val_loss', 
        patience=10,        
        restore_best_weights=True,
        verbose=1
    )
    
    callbacks_list = [model_checkpoint, early_stopping]

    # --- 4. Entrenar el Modelo (Syllabus 5.8) ---
    print("\n[PASO 4/5] Iniciando entrenamiento (model.fit)...")
    history = model.fit(
        X_train, # Diccionario de inputs
        y_train, 
        epochs=config.NN_EPOCHS,
        batch_size=config.NN_BATCH_SIZE,
        validation_data=(X_val, y_val), # Datos de validación
        callbacks=callbacks_list,
        verbose=1
    )
    
    print("\n[PASO 5/5] ¡Entrenamiento finalizado!")
    print(f"El mejor modelo ha sido guardado en: {config.NN_MODEL_PATH}")

    # --- 6. Guardar Historial con Pandas ---
    print("Guardando historial de entrenamiento para análisis con Pandas...")
    hist_df = pd.DataFrame(history.history)
    hist_csv_file = os.path.join(config.MODELS_DIR, 'training_history.csv')
    
    try:
        hist_df.to_csv(hist_csv_file, index=False)
        print(f"Historial guardado exitosamente en: {hist_csv_file}")
    except Exception as e:
        print(f"Error al guardar el historial: {e}")

if __name__ == '__main__':
    train_model()