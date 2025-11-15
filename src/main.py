import sys
# Importamos desde PyQt6 en lugar de PyQt5
from PyQt6.QtWidgets import QApplication 
from src.gui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec()) # .exec() es el preferido en PyQt6, aunque .exec_() aún funciona por compatibilidad

if __name__ == "__main__":
    main()