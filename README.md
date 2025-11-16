# 🤖 Sistema Experto Híbrido de Póker Texas Hold'em

Este es un proyecto académico para el curso de **Sistemas Expertos**, que implementa un sistema de asistencia para la toma de decisiones en la fase Pre-Flop del póker Texas Hold'em (6-Max).

El sistema es una **arquitectura híbrida** que combina un motor de reglas determinista (basado en estrategia GTO) con dos redes neuronales (IA) para clonación de reglas y análisis adaptativo de oponentes, todo presentado en una interfaz gráfica de usuario compacta construida con PyQt6.

## 🛠️ Herramientas y Frameworks

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-6.7%2B-orange)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.20%2B-F7901E)
![Keras](https://img.shields.io/badge/Keras-3.12%2B-D00000)
![Pandas](https://img.shields.io/badge/Pandas-2.3%2B-150458)
![NumPy](https://img.shields.io/badge/NumPy-2.2%2B-013243)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.7%2B-F7931E)
![Joblib](https://img.shields.io/badge/Joblib-1.5%2B-grey)
![License](https://img.shields.io/badge/License-UNHEVAL-green)

## 👥 Integrantes del Proyecto

**Curso:** Sistemas Expertos  
**Ciclo:** 2025-2  
**Instituci&oacute;n:** Universidad Nacional Hermilio Valdiz&aacute;n - <mark>UNHEVAL</mark>    
**Facultad:** Facultad de Ingenier&iacute;a Industrial, de Sistemas y Mecatr&oacute;nica - <mark>FIISMEC</mark>  
<mark style="background-color: #006400ff; color: white;">**Ingeniero/a a cargo del curso:** Dra. In&eacute;s Jes&uacute;s Tolentino</mark>

### Equipo de Desarrollo

- **Jara Eugenio, Yhojan Daniel** - Desarrollador en frameworks de Python
- **Leon Laurencio, Christian Imanol** - Desarrollador en frameworks de Python
- **Sotomayor Salas, Luigui Joan** - Desarrollador e Investigador del GTO (pre-flop)
- **Caldas Bahamonde, Arturo Jes&uacute;s** - Desarrollador y Estratega de Poker

---

## ✨ Características Principales

* **GUI Compacta y Flotante:** Interfaz de usuario construida con PyQt6, diseñada para ser una ventana "flotante" que no interrumpe el juego.
* **Soporte de Temas (Claro/Oscuro):** La interfaz respeta los temas nativos del sistema operativo (probado en Ubuntu 22.04).
* **Matriz de Manos Interactiva:** Visualizador de 13x13 que colorea las 169 manos iniciales según la acción recomendada (Raise, Call, o Fold).
* **Tres Motores de Inferencia:**
    1.  **Motor de Reglas:** Un motor determinista basado en reglas GTO (Game Theory Optimal) codificadas.
    2.  **IA Clon GTO:** Una red neuronal entrenada para replicar el Motor de Reglas (99.5% de precisión).
    3.  **IA Híbrida (Adaptativa):** Un sistema avanzado que combina el "Clon GTO" con una segunda red neuronal (76.7% de precisión) que clasifica y se adapta al estilo del oponente.
* **Análisis de Oponentes:** Un panel de entrada para simular las 17 estadísticas clave de un oponente, que alimenta a la IA Híbrida.
* **Simulador de Datos:** Un script de herramientas (`tools/simulator.py`) capaz de generar 40,000+ muestras de datos sintéticos de perfiles de oponentes (TAG, LAG, TP, LP) para el entrenamiento.

## 🏗️ Arquitectura del Proyecto

El proyecto sigue una arquitectura modular separada por responsabilidades, alineada con el informe formal (`INFORME_SE_POKER.pdf`).

```
SISTEMA_EXPERTO_POKER/
├── data/
│   └── opponent_data_advanced.csv
├── models/
│   ├── nn_model.h5
│   ├── opponent_model_advanced.h5
│   └── opponent_scaler.joblib
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   └── expert_system.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── card_definitions.py
│   │   ├── dataset_manager.py
│   │   ├── hand_rankings.py
│   │   └── opponent_profiles.py
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── components.py
│   │   └── main_window.py
│   ├── neural_network/
│   │   ├── __init__.py
│   │   ├── model.py
│   │   ├── opponent_manager.py
│   │   ├── opponent_model.py
│   │   ├── opponent_trainer.py
│   │   └── trainer.py
│   ├── rules/
│   │   ├── __init__.py
│   │   └── preflop_rules.py
│   └── main.py
├── tools/
│   └── simulator.py
├── config.py
├── INFORME_SE_POKER.pdf
├── README.md
└── requirements.txt
```

## ⚙️ Instalación y Ejecución

### 1.  Clona este repositorio.
### 2.  Crea un entorno virtual e instala las dependencias:
    ```bash
    # Crea el entorno
    python -m venv venv
    source venv/bin/activate  # En Linux/macOS
    
    # Instala las dependencias
    pip install PyQt6 tensorflow keras pandas numpy scikit-learn joblib h5py
    ```

## Generación de Modelos

Antes de ejecutar la GUI, debes generar los archivos de modelo y datos.

### 1. Generar Datos de Oponentes**
Ejecuta el simulador para crear el archivo `data/opponent_data_advanced.csv`.
*(Este paso puede tardar unos minutos)*

```
python tools/simulator.py
```
### 2. Entrenar las Redes Neuronales Ejecuta los dos scripts de entrenamiento para crear los modelos en la carpeta models/.

```
# Entrena el "Clon GTO" (crea nn_model.h5)
python -m src.neural_network.trainer

# Entrena el "Clasificador de Oponentes" (crea opponent_model_advanced.h5 y opponent_scaler.joblib)
python -m src.neural_network.opponent_trainer
```
### 3. Ejecutar la Aplicación Principal
Una vez que todos los archivos en models/ y data/ estén generados, ¡puedes lanzar la GUI!

```
python -m src.main
```
## Lógica del Proyecto y Arquitectura Híbrida
Este proyecto implementa la arquitectura descrita en el informe INFORME_SE_POKER.pdf, demostrando un sistema experto híbrido con tres modos de operación.

### 1. Motor de Reglas (GTO Base)
Implementa un motor de reglas determinista (src/rules/preflop_rules.py) que sirve como la "verdad GTO" codificada manualmente. Este modo es 100% explicable y sirve como línea base para la validación.

### 2. IA Clon GTO (IA Pura)
Este modo utiliza una red neuronal (nn_model.h5) que fue entrenada para clonar el motor de reglas. El resultado es un "clon" de IA con 99.5% de precisión, que demuestra cómo un modelo conexionista (IA) puede aprender y replicar eficientemente la lógica simbólica (reglas).

### 3. IA Híbrida (GTO + Adaptación)
Este es el modo más avanzado del sistema y combina dos redes neuronales:

#### Clasificación: 
Primero, una IA clasificadora (opponent_model_advanced.h5) analiza 17 estadísticas del rival (ingresadas en la GUI) para predecir su estilo de juego (TAG, LAG, TP, LP) con una precisión del 76.7%.

#### Ajuste: Segundo, el sistema obtiene la recomendación base del "Clon GTO".

Resultado: Finalmente, una lógica de ajuste (_apply_exploitative_logic) modifica la decisión GTO basándose en el estilo del oponente (ej. "jugar más agresivo contra un rival LAG"), creando un sistema verdaderamente adaptativo.