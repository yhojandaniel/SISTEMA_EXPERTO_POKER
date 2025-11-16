import pandas as pd
import matplotlib.pyplot as plt
import os

# --- Configuración ---
# El script buscará la carpeta 'models' en el mismo directorio
csv_file_path = "models/opponent_training_history_advanced.csv"
output_plot_accuracy = "anexo_d_accuracy_plot.png"
output_plot_loss = "anexo_d_loss_plot.png"

# Estilo para que se vea bien
plt.style.use('ggplot')

# --- 1. Cargar los datos ---
if not os.path.exists(csv_file_path):
    print(f"Error: No se encontró el archivo {csv_file_path}")
    print("Asegúrate de que el archivo existe en la carpeta 'models/'.")
else:
    print(f"Archivo {csv_file_path} encontrado. Generando gráficas...")
    df = pd.read_csv(csv_file_path)

    # --- 2. Generar Gráfica 1: Precisión (Accuracy) ---
    plt.figure(figsize=(10, 6))
    plt.plot(df['accuracy'], label='Precisión de Entrenamiento (accuracy)')
    plt.plot(df['val_accuracy'], label='Precisión de Validación (val_accuracy)')
    
    # Resaltar el pico de val_accuracy
    best_epoch = df['val_accuracy'].idxmax()
    best_acc = df['val_accuracy'].max()
    plt.axvline(x=best_epoch, color='blue', linestyle='--', linewidth=1, label=f'Mejor Precisión: {best_acc:.4f} (Época {best_epoch+1})')
    
    plt.title('Anexo D-1: Curva de Precisión (IA Clasificadora)')
    plt.xlabel('Época')
    plt.ylabel('Precisión (Accuracy)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_plot_accuracy)
    
    print(f"Gráfica de Precisión guardada en: {output_plot_accuracy}")

    # --- 3. Generar Gráfica 2: Pérdida (Loss) ---
    plt.figure(figsize=(10, 6))
    plt.plot(df['loss'], label='Pérdida de Entrenamiento (loss)')
    plt.plot(df['val_loss'], label='Pérdida de Validación (val_loss)')
    
    # Resaltar la pérdida mínima
    best_loss_epoch = df['val_loss'].idxmin()
    min_loss = df['val_loss'].min()
    plt.axvline(x=best_loss_epoch, color='red', linestyle='--', linewidth=1, label=f'Menor Pérdida: {min_loss:.4f} (Época {best_loss_epoch+1})')
    
    plt.title('Anexo D-2: Curva de Pérdida (IA Clasificadora)')
    plt.xlabel('Época')
    plt.ylabel('Pérdida (Loss)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_plot_loss)

    print(f"Gráfica de Pérdida guardada en: {output_plot_loss}")

print("Proceso de generación de gráficas completado.")