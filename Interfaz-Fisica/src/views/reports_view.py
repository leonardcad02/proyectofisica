# -*- coding: utf-8 -*-
"""
Reports Presenter and View - MVP implementation for reports dialog.
"""
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Add parent paths for imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR.parent / 'Views'))

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QDialog, QFileDialog, QMessageBox

# Import generated UI - adjust path as needed
from windowReports import Ui_Reportes

from services.database_service import SuperconductorRepository, DatabaseError
from services.export_service import PDFExporter, ExportError
from models.superconductor import SuperconductorSample


class ReportsPresenter:
    """
    Presenter for the Reports dialog.
    
    Handles business logic for:
    - Saving sample data to database
    - Exporting reports to PDF
    """
    
    def __init__(self, view: 'ReportsView'):
        """
        Initialize presenter.
        
        Args:
            view: The reports view instance
        """
        self._view = view
        self._repository = SuperconductorRepository()
        self._pdf_exporter = PDFExporter()
        self._current_sample: Optional[SuperconductorSample] = None
    
    def set_sample(self, sample: SuperconductorSample):
        """
        Set the current sample data.
        
        Args:
            sample: SuperconductorSample with calculated parameters
        """
        self._current_sample = sample
        self._view.update_table(sample.to_dict())
    
    def set_sample_from_dict(self, data: Dict[str, Any]):
        """
        Set sample data from dictionary.
        
        Args:
            data: Dictionary with sample parameters
        """
        self._current_sample = SuperconductorSample(
            name=data.get('sample_name', ''),
            tc=float(data.get('tc', 0)),
            tirr=float(data.get('tirr', 0)),
            tco=float(data.get('tco', 0)),
            dimensionality=float(data.get('dimensionality', 0)),
            asl=float(data.get('asl', 0)),
            bld=float(data.get('bld', 0)),
            coherence_length_ab=float(data.get('coherence_ab', 0)),
            coherence_length_c=float(data.get('coherence_c', 0)),
            gamma=float(data.get('gamma', 0)),
            date=datetime.strptime(data.get('date', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d')
        )
        self._view.update_table(data)
    
    def save_to_database(self) -> bool:
        """
        Save current sample to database.
        
        Returns:
            True if successful
        """
        if self._current_sample is None or not self._current_sample.name:
            self._view.show_error("Error", "No sample data to save")
            return False
        
        try:
            sample_data = self._current_sample.to_dict()
            self._repository.save_sample(sample_data)
            self._view.show_info("Success", "Data saved to database successfully")
            return True
            
        except DatabaseError as e:
            self._view.show_error("Database Error", str(e))
            return False
    
    def export_to_pdf(self, file_path: str) -> bool:
        """
        Export current sample report to PDF.
        
        Args:
            file_path: Output file path
            
        Returns:
            True if successful
        """
        if self._current_sample is None:
            self._view.show_error("Error", "No data to export")
            return False
        
        try:
            sample_data = self._current_sample.to_dict()
            self._pdf_exporter.export(sample_data, file_path)
            self._view.show_info("Success", "PDF exported successfully")
            return True
            
        except ExportError as e:
            self._view.show_error("Export Error", str(e))
            return False
    
    def get_report_html(self) -> str:
        """
        Get HTML content for report preview.
        
        Returns:
            HTML string
        """
        if self._current_sample is None:
            return ""
        
        return self._pdf_exporter.generate_html(self._current_sample.to_dict())


class ReportsView(QDialog, Ui_Reportes):
    """
    View for the Reports dialog.
    
    Inherits from generated UI and implements view logic.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        
        self._presenter = ReportsPresenter(self)
        self._setup_table_headers()
        self._connect_signals()
        
        # QTextDocument for PDF export
        self._document = QtGui.QTextDocument()
    
    def _setup_table_headers(self):
        """Setup table column headers."""
        headers = [
            "Sample", "Tc (K)", "Tirr (K)", "Tco (K)", "χ",
            "Ax (1/K)", "Bld x10⁻²", "ξab(0) (Å)", "ξc(0) (Å)",
            "γ", "Date"
        ]
        
        for i, header in enumerate(headers):
            self.tableaboveTco.setItem(0, i, QtWidgets.QTableWidgetItem(header))
    
    def _connect_signals(self):
        """Connect UI signals to handlers."""
        self.exportopdf.clicked.connect(self._on_export_pdf)
        self.saveDatabase.clicked.connect(self._on_save_database)
    
    def set_sample_data(self, sample: SuperconductorSample):
        """
        Set sample data from SuperconductorSample model.
        
        Args:
            sample: Sample with calculated parameters
        """
        self._presenter.set_sample(sample)
    
    def set_data_from_dict(
        self,
        muestra: str = "",
        tc: float = 0,
        tirr: float = 0,
        tco: float = 0,
        dimensionalidad: float = 0,
        asl: float = 0,
        bld: float = 0,
        longitud_ab: float = 0,
        longitud_c: float = 0,
        gamma: float = 0,
        fecha: str = ""
    ):
        """
        Set sample data from individual parameters.
        Maintains compatibility with legacy code.
        """
        data = {
            'sample_name': muestra,
            'tc': tc,
            'tirr': tirr,
            'tco': tco,
            'dimensionality': dimensionalidad,
            'asl': asl,
            'bld': bld,
            'coherence_ab': longitud_ab,
            'coherence_c': longitud_c,
            'gamma': gamma,
            'date': fecha or datetime.now().strftime('%Y-%m-%d')
        }
        self._presenter.set_sample_from_dict(data)
    
    def update_table(self, data: Dict[str, Any]):
        """
        Update the results table with sample data.
        
        Args:
            data: Dictionary with sample parameters
        """
        row = 1  # Data row (row 0 is headers)
        
        items = [
            data.get('sample_name', ''),
            f"{data.get('tc', 0):.2f}",
            f"{data.get('tirr', 0):.2f}",
            f"{data.get('tco', 0):.2f}",
            f"{data.get('dimensionality', 0):.2f}",
            f"{float(data.get('asl', 0)):.2E}",
            f"{float(data.get('bld', 0)):.2E}",
            f"{float(data.get('coherence_ab', 0)):.2E}",
            f"{float(data.get('coherence_c', 0)):.2E}",
            f"{float(data.get('gamma', 0)):.2E}",
            data.get('date', '')
        ]
        
        for col, value in enumerate(items):
            self.tableaboveTco.setItem(row, col, QtWidgets.QTableWidgetItem(str(value)))
    
    def _on_export_pdf(self):
        """Handle PDF export button click."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            'Export to PDF',
            'Critical_Parameters',
            'PDF Files (*.pdf);;All Files (*)'
        )
        
        if file_path:
            self._presenter.export_to_pdf(file_path)
    
    def _on_save_database(self):
        """Handle save to database button click."""
        self._presenter.save_to_database()
    
    def show_error(self, title: str, message: str):
        """Show error message."""
        QMessageBox.critical(self, title, message, QMessageBox.Ok)
    
    def show_info(self, title: str, message: str):
        """Show information message."""
        QMessageBox.information(self, title, message, QMessageBox.Ok)
    
    # ==================== Legacy Property Interface ====================
    # These properties maintain compatibility with the original code
    
    @property
    def muestra(self):
        return self._muestra if hasattr(self, '_muestra') else ""
    
    @muestra.setter
    def muestra(self, value):
        self._muestra = value
        self._sync_to_presenter()
    
    @property
    def Tc(self):
        return self._tc if hasattr(self, '_tc') else 0
    
    @Tc.setter
    def Tc(self, value):
        self._tc = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def Tirr(self):
        return self._tirr if hasattr(self, '_tirr') else 0
    
    @Tirr.setter
    def Tirr(self, value):
        self._tirr = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def Tco(self):
        return self._tco if hasattr(self, '_tco') else 0
    
    @Tco.setter
    def Tco(self, value):
        self._tco = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def Asl(self):
        return self._asl if hasattr(self, '_asl') else 0
    
    @Asl.setter
    def Asl(self, value):
        self._asl = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def Bld(self):
        return self._bld if hasattr(self, '_bld') else 0
    
    @Bld.setter
    def Bld(self, value):
        self._bld = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def longitud_coerencia_ab(self):
        return self._longitud_ab if hasattr(self, '_longitud_ab') else 0
    
    @longitud_coerencia_ab.setter
    def longitud_coerencia_ab(self, value):
        self._longitud_ab = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def longitud_coerencia_c(self):
        return self._longitud_c if hasattr(self, '_longitud_c') else 0
    
    @longitud_coerencia_c.setter
    def longitud_coerencia_c(self, value):
        self._longitud_c = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def gamma(self):
        return self._gamma if hasattr(self, '_gamma') else 0
    
    @gamma.setter
    def gamma(self, value):
        self._gamma = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def dimensionalidad(self):
        return self._dimensionalidad if hasattr(self, '_dimensionalidad') else 0
    
    @dimensionalidad.setter
    def dimensionalidad(self, value):
        self._dimensionalidad = float(value) if value else 0
        self._sync_to_presenter()
    
    @property
    def Fecha(self):
        return self._fecha if hasattr(self, '_fecha') else ""
    
    @Fecha.setter
    def Fecha(self, value):
        self._fecha = value
        self._sync_to_presenter()
    
    def _sync_to_presenter(self):
        """Sync legacy properties to presenter."""
        if all(hasattr(self, attr) for attr in ['_muestra', '_tc']):
            self.set_data_from_dict(
                muestra=getattr(self, '_muestra', ''),
                tc=getattr(self, '_tc', 0),
                tirr=getattr(self, '_tirr', 0),
                tco=getattr(self, '_tco', 0),
                dimensionalidad=getattr(self, '_dimensionalidad', 0),
                asl=getattr(self, '_asl', 0),
                bld=getattr(self, '_bld', 0),
                longitud_ab=getattr(self, '_longitud_ab', 0),
                longitud_c=getattr(self, '_longitud_c', 0),
                gamma=getattr(self, '_gamma', 0),
                fecha=getattr(self, '_fecha', '')
            )


# Alias for backward compatibility
reportes = ReportsView
