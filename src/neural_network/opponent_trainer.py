# src/neural_network/opponent_trainer.py
import os
import pandas as pd
import joblib
import config
from keras.callbacks import ModelCheckpoint, EarlyStopping

# ¡Importamos nuestros módulos actualizados!
from src.neural_network.opponent_manager import load_opponent_data, FEATURES, NUM_CLASSES
from src.neural_network.opponent_model import build_opponent_nn

OPPONENT_MODEL_PATH = os.path.join(config.MODELS_DIR, 'opponent_model_advanced.h5')
HISTORY_CSV_PATH = os.path.join(config.MODELS_DIR, 'opponent_training_history_advanced.csv')

def train_opponent_model():
    print("--- Proceso de Re-Entrenamiento de la IA Clasificadora (Fase 2) ---")
    
    # --- 1. Preparar Datos ---
    print("\n[PASO 1/4] Cargando y preparando datos AVANZADOS de oponentes...")
    data = load_opponent_data()
    if data is None:
        return
    
    X_train, X_val, y_train, y_val, scaler = data

    # --- 2. Construir Modelo ---
    print("\n[PASO 2/4] Construyendo arquitectura de la Red Neuronal...")
    # Usamos las constantes de config
    num_features = len(config.OPPONENT_FEATURES)
    num_classes = config.OPPONENT_NUM_CLASSES
    
    model = build_opponent_nn(
        num_features=num_features, 
        num_classes=num_classes
    )
    model.summary()

    # --- 3. Configurar Callbacks ---
    print("\n[PASO 3/4] Configurando Callbacks...")
    os.makedirs(config.MODELS_DIR, exist_ok=True)
    
    model_checkpoint = ModelCheckpoint(
        filepath=OPPONENT_MODEL_PATH,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )
    
    early_stopping = EarlyStopping(
        monitor='val_loss', 
        patience=20, # Aumentamos la paciencia
        restore_best_weights=True,
        verbose=1
    )
    callbacks_list = [model_checkpoint, early_stopping]

    # --- 4. Entrenar el Modelo ---
    print("\n[PASO 4/4] Iniciando entrenamiento...")
    history = model.fit(
        X_train,
        y_train,
        epochs=50, # Aumentamos las épocas
        batch_size=config.NN_BATCH_SIZE, # 32
        validation_data=(X_val, y_val),
        callbacks=callbacks_list,
        verbose=1
    )
    
    print("\n¡Entrenamiento finalizado!")
    print(f"El mejor modelo ha sido guardado en: {OPPONENT_MODEL_PATH}")

    hist_df = pd.DataFrame(history.history)
    hist_df.to_csv(HISTORY_CSV_PATH, index=False)
    print(f"Historial guardado exitosamente en: {HISTORY_CSV_PATH}")
    
    # --- ¡NUEVO! PASO 7: Guardar el Scaler ---
    print(f"Guardando el scaler para producción...")
    scaler_path = os.path.join(config.MODELS_DIR, 'opponent_scaler.joblib')
    joblib.dump(scaler, scaler_path)
    print(f"Scaler guardado exitosamente en: {scaler_path}")

if __name__ == '__main__':
    train_opponent_model()