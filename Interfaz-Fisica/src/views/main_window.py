# -*- coding: utf-8 -*-
"""
Main Window View - MVP implementation for the application entry point.
"""
import sys
from pathlib import Path
from typing import Optional

# Add parent paths for imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR.parent / 'Views'))

from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QMainWindow, QApplication

# Import generated UI
from ventana_principal import Ui_mainWindow


class MainWindowPresenter:
    """
    Presenter for the Main Window.
    
    Handles navigation between different application views.
    """
    
    def __init__(self, view: 'MainWindowView'):
        """
        Initialize presenter.
        
        Args:
            view: The main window view instance
        """
        self._view = view
        self._analysis_window: Optional['AnalysisWindow'] = None
        self._help_window = None
    
    def open_data_entry(self):
        """Open the data entry/analysis window."""
        from views.analysis_window import AnalysisWindow
        
        self._view.hide()
        self._analysis_window = AnalysisWindow()
        self._analysis_window.show()
        
        # Connect close event to show main window again
        self._analysis_window.destroyed.connect(self._view.show)
    
    def open_theoretical_description(self):
        """Open the theoretical model description."""
        # This could open a PDF or HTML viewer with theory documentation
        self._view.show_info(
            "Theoretical Model",
            "The theoretical model description explains the physics "
            "behind critical parameter calculations in high-temperature "
            "superconductors based on magnetic fluctuation analysis.\n\n"
            "This includes:\n"
            "- Critical Temperature (Tc) determination\n"
            "- Irreversibility Temperature (Tirr)\n"
            "- Onset Temperature (Tco)\n"
            "- Coherence Length calculations\n"
            "- Dimensionality analysis"
        )
    
    def open_software_manual(self):
        """Open the software manual/help."""
        from views.help_view import HelpView
        
        self._help_window = HelpView(self._view)
        self._help_window.show()
    
    def open_abbreviations(self):
        """Show abbreviations and symbols used."""
        abbreviations_text = """
<h3>Abbreviations and Symbols</h3>

<h4>Temperatures</h4>
<ul>
<li><b>Tc</b> - Critical Temperature (K)</li>
<li><b>Tirr</b> - Irreversibility Temperature (K)</li>
<li><b>Tco</b> - Onset Temperature (K)</li>
</ul>

<h4>Coherence Lengths</h4>
<ul>
<li><b>ξab(0)</b> - In-plane coherence length at T=0 (Å)</li>
<li><b>ξc(0)</b> - Out-of-plane coherence length at T=0 (Å)</li>
</ul>

<h4>Other Parameters</h4>
<ul>
<li><b>χ</b> - Dimensionality parameter</li>
<li><b>γ</b> - Anisotropy parameter (gamma)</li>
<li><b>H</b> - Applied magnetic field (Oe)</li>
<li><b>Φ₀</b> - Magnetic flux quantum</li>
<li><b>μ₀</b> - Permeability of free space</li>
<li><b>kB</b> - Boltzmann constant</li>
</ul>

<h4>Acronyms</h4>
<ul>
<li><b>HTCS</b> - High-Temperature Superconductors</li>
<li><b>ZFC</b> - Zero Field Cooling</li>
<li><b>FC</b> - Field Cooling</li>
</ul>
"""
        self._view.show_html_info("Abbreviations", abbreviations_text)


class MainWindowView(QMainWindow, Ui_mainWindow):
    """
    Main Window View - Application entry point.
    
    Provides navigation to different application features.
    """
    
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
        self._presenter = MainWindowPresenter(self)
        
        self._setup_window()
        self._connect_signals()
    
    def _setup_window(self):
        """Setup window properties."""
        self.setWindowTitle("Critical Parameters - HTCS Analysis")
        
        # Optional: Set window icon
        # self.setWindowIcon(QtGui.QIcon("../Img/icon.png"))
    
    def _connect_signals(self):
        """Connect UI signals to handlers."""
        self.DataEntry.clicked.connect(self._presenter.open_data_entry)
        self.Description.clicked.connect(self._presenter.open_theoretical_description)
        self.SoftwareDescription.clicked.connect(self._presenter.open_software_manual)
        self.Abbreviations.clicked.connect(self._presenter.open_abbreviations)
    
    def show_info(self, title: str, message: str):
        """Show information message."""
        QtWidgets.QMessageBox.information(self, title, message)
    
    def show_html_info(self, title: str, html_content: str):
        """Show HTML content in a dialog."""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(500, 400)
        
        layout = QtWidgets.QVBoxLayout(dialog)
        
        text_browser = QtWidgets.QTextBrowser()
        text_browser.setHtml(html_content)
        layout.addWidget(text_browser)
        
        close_btn = QtWidgets.QPushButton("Close")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    
    # Optional: Set application style
    # app.setStyle('Fusion')
    
    window = MainWindowView()
    window.show()
    
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
