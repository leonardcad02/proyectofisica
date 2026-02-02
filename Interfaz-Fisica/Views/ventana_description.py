# -*- coding: utf-8 -*-

"""
Ventana de descripción del modelo teórico
Muestra información sobre el modelo de fluctuaciones magnéticas en superconductores
"""

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_TheoreticalModel(object):
    def setupUi(self, ventana):
        ventana.setObjectName("ventana")
        ventana.setEnabled(True)
        ventana.resize(800, 600)
        ventana.setMinimumSize(800, 600)
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap("../Img/Telematica.png"), QtGui.QIcon.Normal, QtGui.QIcon.Off)
        ventana.setWindowIcon(icon)
        ventana.setAutoFillBackground(False)
        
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
        
        # Área de texto con la descripción del modelo
        self.textEdit = QtWidgets.QTextEdit(ventana)
        self.textEdit.setEnabled(True)
        self.textEdit.setReadOnly(True)
        self.textEdit.setGeometry(QtCore.QRect(20, 60, 760, 420))
        self.textEdit.setFocusPolicy(QtCore.Qt.ClickFocus)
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
        self.logoGSM.setGeometry(QtCore.QRect(630, 490, 80, 80))
        self.logoGSM.setText("")
        self.logoGSM.setPixmap(QtGui.QPixmap("../Img/GSM.jpg"))
        self.logoGSM.setScaledContents(True)
        self.logoGSM.setObjectName("logoGSM")
        
        # Logo UPTC
        self.logoUPTC = QtWidgets.QLabel(ventana)
        self.logoUPTC.setGeometry(QtCore.QRect(720, 490, 60, 80))
        self.logoUPTC.setText("")
        self.logoUPTC.setPixmap(QtGui.QPixmap("../Img/Uptc_Logo.png"))
        self.logoUPTC.setScaledContents(True)
        self.logoUPTC.setObjectName("logoUPTC")
        
        # Botón cerrar
        self.closeButton = QtWidgets.QPushButton(ventana)
        self.closeButton.setGeometry(QtCore.QRect(350, 510, 100, 35))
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
        ventana.setWindowTitle(_translate("ventana", "Description of the Theoretical Model"))
        self.titleLabel.setText(_translate("ventana", "THEORETICAL MODEL: MAGNETIC FLUCTUATIONS IN HTCS"))
        self.closeButton.setText(_translate("ventana", "Close"))
        
        # Descripción detallada del modelo teórico
        self.textEdit.setHtml(_translate("ventana", """
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.0//EN" "http://www.w3.org/TR/REC-html40/strict.dtd">
<html><head><style type="text/css">
p, li { white-space: pre-wrap; }
h2 { color: #2c3e50; margin-top: 15px; }
</style></head>
<body style="font-family:'Times New Roman'; font-size:11pt; font-weight:400;">

<h2>1. Introduction to Superconductivity</h2>
<p align="justify">
Superconductors are materials that exhibit zero electrical resistance and perfect diamagnetic behavior 
(Meissner effect) below a critical temperature (T<sub>c</sub>). High-Temperature Superconductors (HTCS) 
have been the focus of extensive research due to their unique planar anisotropy and potential applications 
in various technological fields.
</p>

<h2>2. Magnetic Fluctuations Model</h2>
<p align="justify">
The magnetic fluctuations model is based on the analysis of magnetization behavior in superconducting 
materials near the critical temperature. This model considers the thermal fluctuations of the order 
parameter and their effect on the magnetic properties of the material.
</p>

<p align="justify">
The magnetization <b>M</b> in the fluctuation regime can be described by:
</p>
<p align="center" style="font-size:12pt;">
<b>M = -k<sub>B</sub>T · ∂ln(Z)/∂H</b>
</p>
<p align="justify">
where Z is the partition function, k<sub>B</sub> is Boltzmann's constant, T is temperature, and H is the applied magnetic field.
</p>

<h2>3. Critical Parameters</h2>
<p align="justify">
The model allows the calculation of several critical superconducting parameters:
</p>
<ul>
<li><b>Critical Temperature (T<sub>c</sub>):</b> Temperature below which the material becomes superconducting.</li>
<li><b>Coherence Length (ξ):</b> Characteristic length scale over which the superconducting order parameter varies.</li>
<li><b>Penetration Depth (λ):</b> Distance over which an external magnetic field penetrates into the superconductor.</li>
<li><b>Ginzburg-Landau Parameter (κ = λ/ξ):</b> Determines whether the superconductor is Type I (κ < 1/√2) or Type II (κ > 1/√2).</li>
</ul>

<h2>4. Scaling Analysis</h2>
<p align="justify">
The scaling behavior of magnetization near T<sub>c</sub> follows:
</p>
<p align="center" style="font-size:12pt;">
<b>M/H<sup>1/2</sup> = f(t/H<sup>1/2Δ</sup>)</b>
</p>
<p align="justify">
where t = (T - T<sub>c</sub>)/T<sub>c</sub> is the reduced temperature and Δ is the critical exponent 
related to the dimensionality of fluctuations.
</p>

<h2>5. Data Analysis Methodology</h2>
<p align="justify">
This software implements the following analysis steps:
</p>
<ol>
<li>Import experimental magnetization vs. temperature data at various magnetic fields.</li>
<li>Apply linear regression to identify the linear region of M vs. T curves.</li>
<li>Extract the critical temperature from the intersection of linear fits.</li>
<li>Calculate coherence length using the fluctuation analysis.</li>
<li>Generate reports with calculated parameters and statistical analysis.</li>
</ol>

<h2>References</h2>
<p style="font-size:10pt;">
• Tinkham, M. (2004). Introduction to Superconductivity. Dover Publications.<br>
• Blatter, G. et al. (1994). Vortices in high-temperature superconductors. Rev. Mod. Phys. 66, 1125.<br>
• Larkin, A. & Varlamov, A. (2005). Theory of Fluctuations in Superconductors. Oxford University Press.
</p>

</body></html>
"""))


class TheoreticalModelWindow(QtWidgets.QDialog, Ui_TheoreticalModel):
    """Ventana de diálogo para mostrar la descripción del modelo teórico"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    ventana = QtWidgets.QDialog()
    ui = Ui_TheoreticalModel()
    ui.setupUi(ventana)
    ventana.show()
    sys.exit(app.exec_())
