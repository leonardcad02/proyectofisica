# -*- coding: utf-8 -*-
"""
Help View - MVP implementation for help dialog.
"""
import sys
from pathlib import Path

# Add parent paths for imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR.parent / 'Views'))

from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QDialog

# Import generated UI
from ventana_help import Ui_Help


class HelpPresenter:
    """
    Presenter for the Help dialog.
    
    Manages help content and documentation.
    """
    
    HELP_CONTENT = """
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.0//EN" "http://www.w3.org/TR/REC-html40/strict.dtd">
<html>
<head>
<meta name="qrichtext" content="1" />
<style type="text/css">
p, li { white-space: pre-wrap; }
h2 { color: #333366; }
h3 { color: #666699; }
</style>
</head>
<body style="font-family:'Segoe UI'; font-size:10pt; font-weight:400; font-style:normal;">

<h2>Superconductor Critical Parameter Analysis</h2>

<p align="justify">
Los superconductores tienen resistencia eléctrica cero y se comportan como 
diamagnéticos perfectos, por tal razón presentan diferentes propiedades en la 
magnetización, el calor específico, el efecto termoeléctrico y la conductividad 
térmica.
</p>

<p align="justify">
Los superconductores de alta temperatura crítica en las últimas décadas son el 
centro de innumerables investigaciones debido a su alta anisotropía planar, lo 
que los hacen fuertes candidatos para el estudio del modelo de fluctuaciones 
magnéticas que permite el cálculo de parámetros críticos superconductores como:
</p>

<ul>
<li><b>Longitud de coherencia</b> (ξab, ξc)</li>
<li><b>Longitud de penetración</b></li>
<li><b>Temperatura crítica</b> (Tc, Tirr, Tco)</li>
<li><b>Parámetros de anisotropía</b> (γ)</li>
<li><b>Dimensionalidad</b> (χ)</li>
</ul>

<h3>Uso del Software</h3>

<ol>
<li><b>Input Data:</b> Cargar archivo Excel con datos experimentales (T, M, H)</li>
<li><b>Selección de datos:</b> Usar herramientas de selección para elegir rango ZFC</li>
<li><b>Cálculo de Tc:</b> Realizar regresión lineal en zona de transición</li>
<li><b>Cálculo de Tirr:</b> Determinar temperatura de irreversibilidad</li>
<li><b>Cálculo de Tco:</b> Identificar temperatura onset</li>
<li><b>Longitud de coherencia:</b> Calcular ξab(0) y ξc(0)</li>
<li><b>Dimensionalidad:</b> Determinar parámetro χ</li>
</ol>

<h3>Formato de Datos</h3>

<p>El archivo Excel debe contener columnas con:</p>
<ul>
<li>Columna de Temperatura (K)</li>
<li>Columnas de Magnetización (emu/g) para diferentes campos</li>
</ul>

<h3>Autores</h3>

<p><b>Cristian Leonardo Cárdenas García</b></p>
<p>Universidad Pedagógica y Tecnológica de Colombia</p>
<p>Grupo de Superconductividad y Nuevos Materiales</p>

</body>
</html>
"""
    
    def __init__(self, view: 'HelpView'):
        """
        Initialize presenter.
        
        Args:
            view: The help view instance
        """
        self._view = view
    
    def get_help_content(self) -> str:
        """Get the help content HTML."""
        return self.HELP_CONTENT


class HelpView(QDialog, Ui_Help):
    """
    View for the Help dialog.
    
    Displays application help and documentation.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        
        self._presenter = HelpPresenter(self)
        
        self._setup_window()
    
    def _setup_window(self):
        """Setup window properties."""
        self.setWindowTitle("Help - Superconductor Analysis")
        
        # Set content in text edit
        self.textEdit.setReadOnly(True)
        self.textEdit.setHtml(self._presenter.get_help_content())


# Alias for backward compatibility
ventana_help = HelpView
