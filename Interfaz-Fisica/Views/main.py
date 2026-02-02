"""Documentación del módulo.
Esta aplicacion es un desarrollo de escritorio para simular a partir de la data entregada
paramentros criticos en los superconductores """

__author__ = "Cristian Leonardo Cárdenas Garcia"
__copyright__ = "Copyright 2020"
__credits__ = ["Grupo de Investigación Telematics", "Cristian Leonardo Cárdenas", "Indry","Miguel Angel Mendoza"]
__license__ = "MIT"
__version__ = "1.0.0"
__maintainer__ = "Telematics"
__email__ = "leonardcad02@gmail.com"
__status__ = "Produción"

from PyQt5 import QtWidgets, QtGui
from ventana_principal import Ui_mainWindow
from ventana_description import TheoreticalModelWindow
from ventana_manual import SoftwareManualWindow
from ventana_abbreviations import AbbreviationsWindow
from Aplicacion import App


class MainWindow(QtWidgets.QMainWindow, Ui_mainWindow):
    """Ventana principal de la aplicación."""
    
    def __init__(self, *args, **kwargs):
        QtWidgets.QMainWindow.__init__(self, *args, **kwargs)
        self.setupUi(self)
        
        # Configuración de la ventana
        self.title = 'DETERMINATION OF CRITICAL PARAMETERS FROM STUDY OF MAGNETICS FLUCTUATIONS IN HTCS'
        self.iconName = "../Img/Telematica.png"
        self.setWindowTitle(self.title)
        self.setMinimumSize(800, 520)
        self.setMaximumSize(800, 520)
        self.setWindowIcon(QtGui.QIcon(self.iconName))
        
        # Inicialización de ventanas secundarias
        self._app_window = None
        self._description_window = None
        self._manual_window = None
        self._abbreviations_window = None
        
        # Conexión de señales
        self.DataEntry.clicked.connect(self.abrir)
        self.Description.clicked.connect(self.description)
        self.SoftwareDescription.clicked.connect(self.softwareManual)
        self.Abbreviations.clicked.connect(self.abbreviations)

    def abrir(self):
        """Abre la ventana de entrada de datos."""
        self._app_window = App()

    def description(self):
        """Abre la ventana de descripción del modelo teórico."""
        self._description_window = TheoreticalModelWindow(self)
        self._description_window.show()

    def softwareManual(self):
        """Abre la ventana del manual del software."""
        self._manual_window = SoftwareManualWindow(self)
        self._manual_window.show()

    def abbreviations(self):
        """Abre la ventana de abreviaciones."""
        self._abbreviations_window = AbbreviationsWindow(self)
        self._abbreviations_window.show()


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    window = MainWindow()
    window.show()
    app.exec_()
