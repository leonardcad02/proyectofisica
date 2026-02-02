# -*- coding: utf-8 -*-
"""
Database View - MVP implementation for database dialog.
"""
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add parent paths for imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR.parent / 'Views'))

from PyQt5 import QtCore, QtGui, QtWidgets, QtPrintSupport
from PyQt5.QtWidgets import QDialog, QFileDialog, QMessageBox

# Import generated UI
from windowsDatabase import Ui_Database

from services.database_service import SuperconductorRepository, DatabaseError
from services.export_service import PDFExporter


class DatabasePresenter:
    """
    Presenter for the Database dialog.
    
    Handles business logic for:
    - Searching database records
    - Exporting to PDF
    - Preview functionality
    """
    
    def __init__(self, view: 'DatabaseView'):
        """
        Initialize presenter.
        
        Args:
            view: The database view instance
        """
        self._view = view
        self._repository = SuperconductorRepository()
        self._pdf_exporter = PDFExporter()
        self._current_data: List[Dict[str, Any]] = []
    
    def search_samples(self) -> bool:
        """
        Search all samples from database.
        
        Returns:
            True if records found
        """
        try:
            samples = self._repository.get_all_samples()
            
            if not samples:
                self._view.show_info("Search", "No records found")
                return False
            
            self._current_data = samples
            self._view.display_results(samples)
            return True
            
        except DatabaseError as e:
            self._view.show_error("Database Error", str(e))
            return False
    
    def clear_results(self):
        """Clear search results."""
        self._current_data = []
        self._view.clear_display()
    
    def export_to_pdf(self, file_path: str) -> bool:
        """
        Export current results to PDF.
        
        Args:
            file_path: Output file path
            
        Returns:
            True if successful
        """
        if not self._current_data:
            self._view.show_error("Error", "No data to export")
            return False
        
        try:
            # Generate HTML for all records
            html = self._generate_multi_record_html()
            self._view.print_to_pdf(html, file_path)
            self._view.show_info("Success", "PDF exported successfully")
            return True
            
        except Exception as e:
            self._view.show_error("Export Error", str(e))
            return False
    
    def _generate_multi_record_html(self) -> str:
        """Generate HTML for multiple records."""
        rows = ""
        for sample in self._current_data:
            rows += f"""
            <tr>
                <td>{sample.get('sample_name', '')}</td>
                <td>{sample.get('tc', 0)}</td>
                <td>{sample.get('tirr', 0)}</td>
                <td>{sample.get('tco', 0)}</td>
                <td>{sample.get('dimensionality', 0)}</td>
                <td>{sample.get('asl', 0)}</td>
                <td>{sample.get('bld', 0)}</td>
                <td>{sample.get('coherence_ab', 0)}</td>
                <td>{sample.get('coherence_c', 0)}</td>
                <td>{sample.get('gamma', 0)}</td>
                <td>{sample.get('date', '')}</td>
            </tr>
            """
        
        return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
h3 {{
    font-family: Helvetica-Bold;
    text-align: center;
}}
table {{
    font-family: arial, sans-serif;
    border-collapse: collapse;
    width: 100%;
}}
td {{
    text-align: left;
    padding: 4px 6px;
}}
th {{
    text-align: center;
    padding: 4px;
    background-color: black;
    color: white;
}}
tr:nth-child(even) {{
    background-color: #dddddd;
}}
</style>
</head>
<body>
<h3>Critical Parameters Database</h3>
<table align="center" width="100%" cellspacing="0">
    <tr>
        <th>Sample</th>
        <th>Tc(K)</th>
        <th>Tirr(K)</th>
        <th>Tco(K)</th>
        <th>χ</th>
        <th>Asl</th>
        <th>Bld</th>
        <th>ξab(0)</th>
        <th>ξc(0)</th>
        <th>γ</th>
        <th>Date</th>
    </tr>
    {rows}
</table>
</body>
</html>
"""
    
    def get_preview_html(self) -> str:
        """Get HTML for preview."""
        if not self._current_data:
            return ""
        return self._generate_multi_record_html()


class DatabaseView(QDialog, Ui_Database):
    """
    View for the Database dialog.
    
    Inherits from generated UI and implements view logic.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        
        self._presenter = DatabasePresenter(self)
        self._document = QtGui.QTextDocument()
        
        self._setup_tree()
        self._connect_signals()
    
    def _setup_tree(self):
        """Setup the tree widget."""
        self.treeaboveTco.setRootIsDecorated(True)
        self.treeaboveTco.setHeaderLabels([
            "Sample", "Tc (K)", "Tirr (K)", "Tco (K)", "χ",
            "Asl (1/K)", "Bld", "ξab(0) (Å)", "ξc(0) (Å)",
            "γ", "Date"
        ])
        
        # Set column widths
        for i in range(11):
            self.treeaboveTco.setColumnWidth(i, 80)
        
        self.treeaboveTco.setAlternatingRowColors(True)
    
    def _connect_signals(self):
        """Connect UI signals to handlers."""
        self.searchAbove.clicked.connect(self._on_search)
        self.buttonLimpiar.clicked.connect(self._on_clear)
        self.buttonVistaPrevia.clicked.connect(self._on_preview)
        self.buttonExportarPDF.clicked.connect(self._on_export_pdf)
    
    def display_results(self, samples: List[Dict[str, Any]]):
        """
        Display search results in the tree widget.
        
        Args:
            samples: List of sample dictionaries
        """
        self.treeaboveTco.clear()
        self._document.clear()
        
        items = []
        for sample in samples:
            item = QtWidgets.QTreeWidgetItem([
                str(sample.get('sample_name', '')),
                str(sample.get('tc', '')),
                str(sample.get('tirr', '')),
                str(sample.get('tco', '')),
                str(sample.get('dimensionality', '')),
                str(sample.get('asl', '')),
                str(sample.get('bld', '')),
                str(sample.get('coherence_ab', '')),
                str(sample.get('coherence_c', '')),
                str(sample.get('gamma', '')),
                str(sample.get('date', ''))
            ])
            items.append(item)
        
        self.treeaboveTco.addTopLevelItems(items)
        
        # Store HTML in document for preview/export
        html = self._presenter.get_preview_html()
        self._document.setHtml(html)
    
    def clear_display(self):
        """Clear the display."""
        self._document.clear()
        self.treeaboveTco.clear()
    
    def print_to_pdf(self, html: str, file_path: str):
        """
        Print HTML content to PDF.
        
        Args:
            html: HTML content
            file_path: Output file path
        """
        self._document.setHtml(html)
        
        printer = QtPrintSupport.QPrinter(QtPrintSupport.QPrinter.HighResolution)
        printer.setOutputFormat(QtPrintSupport.QPrinter.PdfFormat)
        printer.setOutputFileName(file_path)
        
        self._document.print_(printer)
    
    def _on_search(self):
        """Handle search button click."""
        self._presenter.search_samples()
    
    def _on_clear(self):
        """Handle clear button click."""
        self._presenter.clear_results()
    
    def _on_preview(self):
        """Handle preview button click."""
        if self._document.isEmpty():
            self.show_error("Preview", "No data to display")
            return
        
        printer = QtPrintSupport.QPrinter(QtPrintSupport.QPrinter.HighResolution)
        
        preview = QtPrintSupport.QPrintPreviewDialog(printer, self)
        preview.setWindowTitle("Preview")
        preview.setWindowFlags(QtCore.Qt.Window)
        preview.resize(800, 800)
        
        # Add PDF export action to preview toolbar
        toolbar = preview.findChildren(QtWidgets.QToolBar)
        if toolbar:
            toolbar[0].addAction(
                QtGui.QIcon("../Img/exportar.png"),
                "Export to PDF",
                self._on_export_pdf
            )
        
        preview.paintRequested.connect(self._on_paint_preview)
        preview.exec_()
    
    def _on_paint_preview(self, printer):
        """Handle preview paint request."""
        self._document.print_(printer)
    
    def _on_export_pdf(self):
        """Handle PDF export button click."""
        if self._document.isEmpty():
            self.show_error("Export", "No data to export")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            'Export to PDF',
            'Database_Export',
            'PDF Files (*.pdf);;All Files (*)'
        )
        
        if file_path:
            self._presenter.export_to_pdf(file_path)
    
    def show_error(self, title: str, message: str):
        """Show error message."""
        QMessageBox.critical(self, title, message, QMessageBox.Ok)
    
    def show_info(self, title: str, message: str):
        """Show information message."""
        QMessageBox.information(self, title, message, QMessageBox.Ok)


# Alias for backward compatibility
windowsDatabase = DatabaseView
