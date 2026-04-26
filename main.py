import sys, random, time
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic
from PyQt6.QtCore import QThread, pyqtSignal, pyqtSlot

class HiloProceso(QThread):
    update_ui = pyqtSignal(int, str, str)
    finished = pyqtSignal()

    def __init__(self, res_text, complejidad):
        super().__init__()
        if "4K" in res_text: self.total = 2160
        elif "2K" in res_text: self.total = 1440
        else: self.total = 1080
        
        self.complejidad = complejidad
        self.t_espera = 0.01 * self.complejidad

    def run(self):
        lineas = 0
        lote = 100
        while lineas < self.total:
            paso_actual = lote if (lineas + lote) <= self.total else (self.total - lineas)
            lineas += paso_actual

            time.sleep(self.t_espera)
            
            color = f"#{random.getrandbits(24):06x}"
            porcentaje = (lineas / self.total) * 100
            detalle = f"{lineas} líneas procesadas ({porcentaje:.2f}%)"
            
            self.update_ui.emit(lineas, detalle, color)
        self.finished.emit()

class Ventana(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)
        
        self.label_valor_slider.setText(str(self.horizontalSlider_complejidad.value()))
        self.horizontalSlider_complejidad.valueChanged.connect(
            lambda v: self.label_valor_slider.setText(str(v))
        )
        self.pushButton_iniciar.clicked.connect(self.comenzar)

    def comenzar(self):
        res = self.comboBox_resolucion.currentText()
        comp = self.horizontalSlider_complejidad.value()
        
        total_lineas = 2160 if "4K" in res else (1440 if "2K" in res else 1080)
        self.progressBar.setRange(0, total_lineas)
        self.progressBar.setValue(0)
        self.pushButton_iniciar.setEnabled(False)

        self.hilo = HiloProceso(res, comp)
        self.hilo.update_ui.connect(self.actualizar_pantalla)
        self.hilo.finished.connect(lambda: self.pushButton_iniciar.setEnabled(True))
        self.hilo.start()

    @pyqtSlot(int, str, str)
    def actualizar_pantalla(self, val, txt, col):
        self.progressBar.setValue(val)
        self.label_detalle.setText(txt)
        self.label_color.setStyleSheet(f"background-color: {col}; border: 2px solid black;")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = Ventana()
    w.show()
    sys.exit(app.exec())