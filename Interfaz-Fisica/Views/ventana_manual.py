# -*- coding: utf-8 -*-

"""
Ventana del Manual del Software
Muestra instrucciones de uso de la aplicación
"""

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_SoftwareManual(object):
    def setupUi(self, ventana):
        ventana.setObjectName("ventana")
        ventana.setEnabled(True)
        ventana.resize(800, 650)
        ventana.setMinimumSize(800, 650)
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap("../Img/Telematica.png"), QtGui.QIcon.Normal, QtGui.QIcon.Off)
        ventana.setWindowIcon(icon)
        
        # Título principal
        self.titleLabel = QtWidgets.QLabel(ventana)
        self.titleLabel.setGeometry(QtCore.QRect(20, 10, 760, 40))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(16)
        font.setBold(True)
        self.titleLabel.setFont(font)
        self.titleLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.titleLabel.setObjectName("titleLabel")
        
        # Área de texto con el manual
        self.textEdit = QtWidgets.QTextEdit(ventana)
        self.textEdit.setEnabled(True)
        self.textEdit.setReadOnly(True)
        self.textEdit.setGeometry(QtCore.QRect(20, 60, 760, 470))
        self.textEdit.setObjectName("textEdit")
        
        # Logo Telematics
        self.logoTelematics = QtWidgets.QLabel(ventana)
        self.logoTelematics.setGeometry(QtCore.QRect(20, 540, 150, 70))
        self.logoTelematics.setText("")
        self.logoTelematics.setPixmap(QtGui.QPixmap("../Img/Telematics.png"))
        self.logoTelematics.setScaledContents(True)
        self.logoTelematics.setObjectName("logoTelematics")
        
        # Logo GSM
        self.logoGSM = QtWidgets.QLabel(ventana)
        self.logoGSM.setGeometry(QtCore.QRect(630, 540, 80, 80))
        self.logoGSM.setText("")
        self.logoGSM.setPixmap(QtGui.QPixmap("../Img/GSM.jpg"))
        self.logoGSM.setScaledContents(True)
        self.logoGSM.setObjectName("logoGSM")
        
        # Logo UPTC
        self.logoUPTC = QtWidgets.QLabel(ventana)
        self.logoUPTC.setGeometry(QtCore.QRect(720, 540, 60, 80))
        self.logoUPTC.setText("")
        self.logoUPTC.setPixmap(QtGui.QPixmap("../Img/Uptc_Logo.png"))
        self.logoUPTC.setScaledContents(True)
        self.logoUPTC.setObjectName("logoUPTC")
        
        # Botón cerrar
        self.closeButton = QtWidgets.QPushButton(ventana)
        self.closeButton.setGeometry(QtCore.QRect(350, 560, 100, 35))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(11)
        font.setBold(True)
        self.closeButton.setFont(font)
        self.closeButton.setObjectName("closeButton")
        self.closeButton.clicked.connect(ventana.close)

        self.retranslateUi(ventana)
        QtCore.QMetaObject.connectSlotsByName(ventana)

    def retranslateUi(self, ventana):
        _translate = QtCore.QCoreApplication.translate
        ventana.setWindowTitle(_translate("ventana", "Software Manual"))
        self.titleLabel.setText(_translate("ventana", "SOFTWARE USER MANUAL"))
        self.closeButton.setText(_translate("ventana", "Close"))
        
        self.textEdit.setHtml(_translate("ventana", """
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.0//EN" "http://www.w3.org/TR/REC-html40/strict.dtd">
<html><head><style type="text/css">
p, li { white-space: pre-wrap; }
h2 { color: #2c3e50; margin-top: 15px; }
h3 { color: #34495e; margin-top: 10px; }
.step { background-color: #ecf0f1; padding: 5px; margin: 5px 0; border-left: 3px solid #3498db; }
</style></head>
<body style="font-family:'Times New Roman'; font-size:11pt;">

<h2>1. Getting Started</h2>
<p align="justify">
This software is designed to calculate critical parameters of High-Temperature Superconductors (HTCS) 
from experimental magnetization data. Follow this guide to use the application effectively.
</p>

<h2>2. Main Menu Options</h2>

<h3>2.1 Input Data</h3>
<p align="justify">
Click this button to load and analyze your experimental data.
</p>
<div class="step">
<b>Step 1:</b> Click "Input Data" on the main screen.<br>
<b>Step 2:</b> Select your data file (CSV or Excel format).<br>
<b>Step 3:</b> The data should contain columns for Temperature (K) and Magnetization (emu/g or A/m).
</div>

<h3>2.2 Description of the Theoretical Model</h3>
<p align="justify">
Opens a window with detailed information about the magnetic fluctuations model used for calculations.
</p>

<h3>2.3 Abbreviations</h3>
<p align="justify">
Displays a list of all abbreviations and symbols used in the software and their meanings.
</p>

<h2>3. Data Input Requirements</h2>
<p align="justify">
Your input file should follow this format:
</p>
<table border="1" cellpadding="5" style="border-collapse: collapse; margin: 10px 0;">
<tr style="background-color: #3498db; color: white;">
    <th>Column</th><th>Description</th><th>Units</th>
</tr>
<tr><td>Temperature</td><td>Sample temperature</td><td>Kelvin (K)</td></tr>
<tr><td>Magnetization</td><td>Measured magnetization</td><td>emu/g or A/m</td></tr>
<tr><td>Magnetic Field</td><td>Applied field (optional)</td><td>Tesla (T) or Oersted (Oe)</td></tr>
</table>

<h2>4. Analysis Process</h2>
<ol>
<li><b>Data Loading:</b> Import your experimental magnetization vs. temperature data.</li>
<li><b>Data Visualization:</b> View plots of M vs. T for different magnetic fields.</li>
<li><b>Linear Regression:</b> The software identifies linear regions and performs regression analysis.</li>
<li><b>Parameter Extraction:</b> Critical temperature (T<sub>c</sub>) and coherence length (ξ) are calculated.</li>
<li><b>Report Generation:</b> Export results to PDF or Excel format.</li>
</ol>

<h2>5. Output Results</h2>
<p align="justify">
The software provides the following calculated parameters:
</p>
<ul>
<li>Critical Temperature (T<sub>c</sub>)</li>
<li>Coherence Length (ξ<sub>ab</sub> and ξ<sub>c</sub>)</li>
<li>Statistical analysis (R², standard deviation)</li>
<li>Graphical representations of the analysis</li>
</ul>

<h2>6. Exporting Results</h2>
<p align="justify">
After analysis, you can export your results:
</p>
<ul>
<li><b>PDF Report:</b> Complete report with graphs and tables.</li>
<li><b>Excel File:</b> Raw data and calculated parameters.</li>
<li><b>CSV File:</b> Simple data export for further processing.</li>
</ul>

<h2>7. Troubleshooting</h2>
<table border="1" cellpadding="5" style="border-collapse: collapse; margin: 10px 0;">
<tr style="background-color: #e74c3c; color: white;">
    <th>Problem</th><th>Solution</th>
</tr>
<tr><td>File won't load</td><td>Check file format (CSV/Excel) and column headers</td></tr>
<tr><td>No graph displayed</td><td>Verify data contains numeric values</td></tr>
<tr><td>Incorrect T<sub>c</sub></td><td>Check temperature units and data range</td></tr>
</table>

<h2>8. Contact & Support</h2>
<p>
<b>Email:</b> leonardcad02@gmail.com<br>
<b>Research Group:</b> Telematics - UPTC<br>
<b>Version:</b> 0.0.1
</p>

</body></html>
"""))


class SoftwareManualWindow(QtWidgets.QDialog, Ui_SoftwareManual):
    """Ventana de diálogo para mostrar el manual del software"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    ventana = QtWidgets.QDialog()
    ui = Ui_SoftwareManual()
    ui.setupUi(ventana)
    ventana.show()
    sys.exit(app.exec_())
