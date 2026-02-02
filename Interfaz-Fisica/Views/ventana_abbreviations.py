# -*- coding: utf-8 -*-

"""
Ventana de Abreviaciones
Muestra las abreviaciones y símbolos utilizados en el software
"""

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_Abbreviations(object):
    def setupUi(self, ventana):
        ventana.setObjectName("ventana")
        ventana.setEnabled(True)
        ventana.resize(700, 600)
        ventana.setMinimumSize(700, 600)
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap("../Img/Telematica.png"), QtGui.QIcon.Normal, QtGui.QIcon.Off)
        ventana.setWindowIcon(icon)
        
        # Título principal
        self.titleLabel = QtWidgets.QLabel(ventana)
        self.titleLabel.setGeometry(QtCore.QRect(20, 10, 660, 40))
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(16)
        font.setBold(True)
        self.titleLabel.setFont(font)
        self.titleLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.titleLabel.setObjectName("titleLabel")
        
        # Área de texto con las abreviaciones
        self.textEdit = QtWidgets.QTextEdit(ventana)
        self.textEdit.setEnabled(True)
        self.textEdit.setReadOnly(True)
        self.textEdit.setGeometry(QtCore.QRect(20, 60, 660, 420))
        self.textEdit.setObjectName("textEdit")
        
        # Logo Telematics
        self.logoTelematics = QtWidgets.QLabel(ventana)
        self.logoTelematics.setGeometry(QtCore.QRect(20, 490, 150, 70))
        self.logoTelematics.setText("")
        self.logoTelematics.setPixmap(QtGui.QPixmap("../Img/Telematics.png"))
        self.logoTelematics.setScaledContents(True)
        self.logoTelematics.setObjectName("logoTelematics")
        
        # Logo GSM
        self.logoGSM = QtWidgets.QLabel(ventana)
        self.logoGSM.setGeometry(QtCore.QRect(530, 490, 80, 80))
        self.logoGSM.setText("")
        self.logoGSM.setPixmap(QtGui.QPixmap("../Img/GSM.jpg"))
        self.logoGSM.setScaledContents(True)
        self.logoGSM.setObjectName("logoGSM")
        
        # Logo UPTC
        self.logoUPTC = QtWidgets.QLabel(ventana)
        self.logoUPTC.setGeometry(QtCore.QRect(620, 490, 60, 80))
        self.logoUPTC.setText("")
        self.logoUPTC.setPixmap(QtGui.QPixmap("../Img/Uptc_Logo.png"))
        self.logoUPTC.setScaledContents(True)
        self.logoUPTC.setObjectName("logoUPTC")
        
        # Botón cerrar
        self.closeButton = QtWidgets.QPushButton(ventana)
        self.closeButton.setGeometry(QtCore.QRect(300, 510, 100, 35))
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
        ventana.setWindowTitle(_translate("ventana", "Abbreviations"))
        self.titleLabel.setText(_translate("ventana", "ABBREVIATIONS AND SYMBOLS"))
        self.closeButton.setText(_translate("ventana", "Close"))
        
        self.textEdit.setHtml(_translate("ventana", """
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.0//EN" "http://www.w3.org/TR/REC-html40/strict.dtd">
<html><head><style type="text/css">
p, li { white-space: pre-wrap; }
h2 { color: #2c3e50; margin-top: 15px; margin-bottom: 10px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; }
th { background-color: #3498db; color: white; padding: 8px; text-align: left; }
td { padding: 6px; border-bottom: 1px solid #ddd; }
tr:hover { background-color: #f5f5f5; }
</style></head>
<body style="font-family:'Times New Roman'; font-size:11pt;">

<h2>Physical Constants</h2>
<table>
<tr><th width="20%">Symbol</th><th width="40%">Name</th><th width="40%">Value / Units</th></tr>
<tr><td><b>k<sub>B</sub></b></td><td>Boltzmann constant</td><td>1.380649 × 10⁻²³ J/K</td></tr>
<tr><td><b>ℏ</b></td><td>Reduced Planck constant</td><td>1.054571 × 10⁻³⁴ J·s</td></tr>
<tr><td><b>μ<sub>0</sub></b></td><td>Vacuum permeability</td><td>4π × 10⁻⁷ H/m</td></tr>
<tr><td><b>Φ<sub>0</sub></b></td><td>Magnetic flux quantum</td><td>2.067833 × 10⁻¹⁵ Wb</td></tr>
<tr><td><b>e</b></td><td>Elementary charge</td><td>1.602176 × 10⁻¹⁹ C</td></tr>
</table>

<h2>Superconducting Parameters</h2>
<table>
<tr><th width="20%">Symbol</th><th width="40%">Name</th><th width="40%">Description</th></tr>
<tr><td><b>T<sub>c</sub></b></td><td>Critical temperature</td><td>Temperature below which superconductivity occurs</td></tr>
<tr><td><b>T<sub>c0</sub></b></td><td>Mean-field critical temperature</td><td>Critical temperature without fluctuations</td></tr>
<tr><td><b>ξ</b></td><td>Coherence length</td><td>Characteristic length of Cooper pairs</td></tr>
<tr><td><b>ξ<sub>ab</sub></b></td><td>In-plane coherence length</td><td>Coherence length in ab-plane</td></tr>
<tr><td><b>ξ<sub>c</sub></b></td><td>Out-of-plane coherence length</td><td>Coherence length along c-axis</td></tr>
<tr><td><b>λ</b></td><td>Penetration depth</td><td>Magnetic field penetration distance</td></tr>
<tr><td><b>κ</b></td><td>Ginzburg-Landau parameter</td><td>κ = λ/ξ (Type I: κ < 0.71, Type II: κ > 0.71)</td></tr>
<tr><td><b>H<sub>c</sub></b></td><td>Thermodynamic critical field</td><td>Critical magnetic field</td></tr>
<tr><td><b>H<sub>c1</sub></b></td><td>Lower critical field</td><td>Field at which vortices start to penetrate</td></tr>
<tr><td><b>H<sub>c2</sub></b></td><td>Upper critical field</td><td>Field at which superconductivity is destroyed</td></tr>
</table>

<h2>Magnetization & Measurements</h2>
<table>
<tr><th width="20%">Symbol</th><th width="40%">Name</th><th width="40%">Units</th></tr>
<tr><td><b>M</b></td><td>Magnetization</td><td>emu/g, A/m, or emu/cm³</td></tr>
<tr><td><b>χ</b></td><td>Magnetic susceptibility</td><td>Dimensionless (SI) or emu/cm³·Oe (CGS)</td></tr>
<tr><td><b>H</b></td><td>Applied magnetic field</td><td>Oe (CGS) or A/m (SI)</td></tr>
<tr><td><b>B</b></td><td>Magnetic induction</td><td>Gauss (G) or Tesla (T)</td></tr>
<tr><td><b>T</b></td><td>Temperature</td><td>Kelvin (K)</td></tr>
</table>

<h2>Mathematical & Statistical Symbols</h2>
<table>
<tr><th width="20%">Symbol</th><th width="40%">Name</th><th width="40%">Description</th></tr>
<tr><td><b>t</b></td><td>Reduced temperature</td><td>t = (T - T<sub>c</sub>)/T<sub>c</sub></td></tr>
<tr><td><b>Δ</b></td><td>Critical exponent</td><td>Fluctuation dimensionality parameter</td></tr>
<tr><td><b>R²</b></td><td>Coefficient of determination</td><td>Measure of regression fit quality</td></tr>
<tr><td><b>σ</b></td><td>Standard deviation</td><td>Statistical dispersion measure</td></tr>
<tr><td><b>∂</b></td><td>Partial derivative</td><td>Rate of change with respect to one variable</td></tr>
</table>

<h2>Acronyms</h2>
<table>
<tr><th width="20%">Acronym</th><th width="80%">Meaning</th></tr>
<tr><td><b>HTCS</b></td><td>High-Temperature Superconductors</td></tr>
<tr><td><b>LTCS</b></td><td>Low-Temperature Superconductors</td></tr>
<tr><td><b>GL</b></td><td>Ginzburg-Landau (theory)</td></tr>
<tr><td><b>BCS</b></td><td>Bardeen-Cooper-Schrieffer (theory)</td></tr>
<tr><td><b>YBCO</b></td><td>Yttrium Barium Copper Oxide (YBa₂Cu₃O₇)</td></tr>
<tr><td><b>BSCCO</b></td><td>Bismuth Strontium Calcium Copper Oxide</td></tr>
<tr><td><b>VSM</b></td><td>Vibrating Sample Magnetometer</td></tr>
<tr><td><b>SQUID</b></td><td>Superconducting Quantum Interference Device</td></tr>
</table>

</body></html>
"""))


class AbbreviationsWindow(QtWidgets.QDialog, Ui_Abbreviations):
    """Ventana de diálogo para mostrar las abreviaciones"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    ventana = QtWidgets.QDialog()
    ui = Ui_Abbreviations()
    ui.setupUi(ventana)
    ventana.show()
    sys.exit(app.exec_())
