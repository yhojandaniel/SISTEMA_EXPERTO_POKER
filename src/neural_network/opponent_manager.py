# src/neural_network/opponent_manager.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from keras.utils import to_categorical
import config
import os

# Usamos las listas desde config.py para mantener todo centralizado
FEATURES = config.OPPONENT_FEATURES
LABEL = 'style'
NUM_CLASSES = config.OPPONENT_NUM_CLASSES

STYLE_MAP = {'TAG': 0, 'LAG': 1, 'TP': 2, 'LP': 3}

def load_opponent_data():
    """
    Carga el CSV AVANZADO, lo preprocesa y lo divide.
    (Basado en la sección 5.2 del informe)
    """
    # 1. Cargar el NUEVO dataset
    csv_path = os.path.join(config.DATA_DIR, 'opponent_data_advanced.csv') # <-- ARCHIVO CAMBIADO
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra el dataset en {csv_path}")
        print("Por favor, ejecuta 'python tools/simulator.py' primero.")
        return None
    
    df = pd.read_csv(csv_path)
    
    # Rellenar NaNs (si los hay) con 0.0
    df = df.fillna(0.0)
    
    # 2. Separar Características (X) y Etiquetas (y)
    X = df[FEATURES]
    y_labels = df[LABEL].map(STYLE_MAP)
    y = to_categorical(y_labels, num_classes=NUM_CLASSES)
    
    # [cite_start]3. Normalizar Características (StandardScaler) [cite: 533-535]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # TODO: Guardar el 'scaler' para usarlo en producción
    
    # [cite_start]4. Dividir en Entrenamiento y Prueba (70/30) [cite: 542-543]
    X_train, X_val, y_train, y_val = train_test_split(
        X_scaled, y, 
        test_size=0.30,
        random_state=42,
        stratify=y_labels
    )
    
    print(f"Datos de oponentes AVANZADOS cargados: {len(X_train)} entrenamiento, {len(X_val)} validación.")
    return X_train, X_val, y_train, y_val, scaler

if __name__ == '__main__':
    load_opponent_data()