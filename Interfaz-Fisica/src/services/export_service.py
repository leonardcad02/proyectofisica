# -*- coding: utf-8 -*-
"""
Export Service - Handles CSV and PDF export operations.
"""
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

import pandas as pd


class ExportError(Exception):
    """Exception raised for export operation errors."""
    pass


class CSVExporter:
    """
    Service for exporting data to CSV format.
    """
    
    def __init__(self, default_output_dir: str = "../Archivos_csv/"):
        """
        Initialize exporter.
        
        Args:
            default_output_dir: Default directory for output files
        """
        self._output_dir = Path(default_output_dir)
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        """Create output directory if it doesn't exist."""
        self._output_dir.mkdir(parents=True, exist_ok=True)
    
    def export(self, data: pd.DataFrame, file_path: str, include_header: bool = True) -> str:
        """
        Export DataFrame to CSV file.
        
        Args:
            data: DataFrame to export
            file_path: Output file path
            include_header: Whether to include column headers
            
        Returns:
            Path to exported file
            
        Raises:
            ExportError: If export fails
        """
        try:
            data.to_csv(file_path, header=include_header, index=False)
            return file_path
        except Exception as e:
            raise ExportError(f"Failed to export CSV: {str(e)}") from e
    
    def export_zfc(self, temperature: pd.Series, magnetization: pd.Series, file_path: Optional[str] = None) -> str:
        """
        Export ZFC calculation data.
        
        Args:
            temperature: Temperature data
            magnetization: Magnetization data
            file_path: Output path (optional)
            
        Returns:
            Path to exported file
        """
        df = pd.DataFrame({
            "Temperatura (K)": temperature,
            "Magnetizacion": magnetization
        })
        
        path = file_path or str(self._output_dir / "ZFC.csv")
        return self.export(df, path)
    
    def export_tc(
        self,
        temperature: pd.Series,
        magnetization: pd.Series,
        regression_x1: pd.Series,
        regression_y1: pd.Series,
        regression_x2: pd.Series,
        regression_y2: pd.Series,
        file_path: Optional[str] = None
    ) -> str:
        """
        Export Tc calculation data with regression lines.
        
        Returns:
            Path to exported file
        """
        df = pd.DataFrame({
            "Temperatura (K)": temperature,
            "Magnetizacion": magnetization,
            "Regresión Fase Normal X": regression_x1,
            "Regresión Fase Normal Y": regression_y1,
            "Regresión Fase Superconductora X": regression_x2,
            "Regresión Fase Superconductora Y": regression_y2
        })
        
        path = file_path or str(self._output_dir / "TC.csv")
        return self.export(df, path)
    
    def export_tirr(
        self,
        temperature_fc: pd.Series,
        magnetization_fc: pd.Series,
        temperature_zfc: pd.Series,
        magnetization_zfc: pd.Series,
        file_path: Optional[str] = None
    ) -> str:
        """
        Export Tirr calculation data (FC and ZFC curves).
        
        Returns:
            Path to exported file
        """
        df = pd.DataFrame({
            "Temperatura_FC (K)": temperature_fc,
            "Magnetizacion_FC": magnetization_fc,
            "Temperatura_ZFC (K)": temperature_zfc,
            "Magnetizacion_ZFC": magnetization_zfc
        })
        
        path = file_path or str(self._output_dir / "Tirr.csv")
        return self.export(df, path)
    
    def export_coherence_length(
        self,
        reduced_temperature: pd.Series,
        delta_t_squared: pd.Series,
        file_path: Optional[str] = None
    ) -> str:
        """
        Export coherence length calculation data.
        
        Returns:
            Path to exported file
        """
        df = pd.DataFrame({
            "Temperatura Reducida (K)": reduced_temperature,
            "Delta T²": delta_t_squared
        })
        
        path = file_path or str(self._output_dir / "Longitud_coherencia.csv")
        return self.export(df, path)
    
    def export_dimensionality(
        self,
        log_temperature: pd.Series,
        log_delta: pd.Series,
        file_path: Optional[str] = None
    ) -> str:
        """
        Export dimensionality calculation data.
        
        Returns:
            Path to exported file
        """
        df = pd.DataFrame({
            "Log Temperatura (K)": log_temperature,
            "Log Delta T": log_delta
        })
        
        path = file_path or str(self._output_dir / "Dimensionalidad.csv")
        return self.export(df, path)


class PDFExporter:
    """
    Service for exporting reports to PDF format.
    Uses QPrinter for PDF generation.
    """
    
    def __init__(self):
        self._template = self._get_html_template()
    
    def _get_html_template(self) -> str:
        """Get HTML template for PDF reports."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial, sans-serif; }
        table {
            border-collapse: collapse;
            margin: 20px auto;
            text-align: center;
            width: 100%;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: center;
        }
        th {
            background-color: #17ec8e;
            color: white;
        }
        tr:nth-child(even) {
            background-color: #f3d2b2;
        }
        h1, h2 {
            text-align: center;
            color: #333;
        }
        .header {
            display: flex;
            justify-content: space-between;
            margin-bottom: 20px;
        }
        img {
            height: 80px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Critical Parameters Report</h1>
    </div>
    <h2>Sample: {sample_name}</h2>
    <h3>Date: {date}</h3>
    <table>
        <tr>
            <th>Parameter</th>
            <th>Value</th>
            <th>Unit</th>
        </tr>
        <tr><td>Tc</td><td>{tc}</td><td>K</td></tr>
        <tr><td>Tirr</td><td>{tirr}</td><td>K</td></tr>
        <tr><td>Tco</td><td>{tco}</td><td>K</td></tr>
        <tr><td>χ (Dimensionality)</td><td>{dimensionality}</td><td>-</td></tr>
        <tr><td>Asl</td><td>{asl}</td><td>1/K</td></tr>
        <tr><td>Bld</td><td>{bld}</td><td>x10⁻²</td></tr>
        <tr><td>ξab(0)</td><td>{coherence_ab}</td><td>Å</td></tr>
        <tr><td>ξc(0)</td><td>{coherence_c}</td><td>Å</td></tr>
        <tr><td>γ</td><td>{gamma}</td><td>-</td></tr>
    </table>
</body>
</html>
"""
    
    def generate_html(self, sample_data: Dict[str, Any]) -> str:
        """
        Generate HTML content for PDF.
        
        Args:
            sample_data: Dictionary with sample parameters
            
        Returns:
            Formatted HTML string
        """
        return self._template.format(
            sample_name=sample_data.get('sample_name', 'N/A'),
            date=sample_data.get('date', datetime.now().strftime('%Y-%m-%d')),
            tc=sample_data.get('tc', 0),
            tirr=sample_data.get('tirr', 0),
            tco=sample_data.get('tco', 0),
            dimensionality=sample_data.get('dimensionality', 0),
            asl=sample_data.get('asl', 0),
            bld=sample_data.get('bld', 0),
            coherence_ab=sample_data.get('coherence_ab', 0),
            coherence_c=sample_data.get('coherence_c', 0),
            gamma=sample_data.get('gamma', 0)
        )
    
    def export(self, sample_data: Dict[str, Any], file_path: str) -> str:
        """
        Export sample data to PDF file.
        
        This method requires PyQt5 for PDF generation.
        
        Args:
            sample_data: Dictionary with sample parameters
            file_path: Output file path
            
        Returns:
            Path to exported file
        """
        try:
            from PyQt5 import QtCore, QtGui, QtPrintSupport
            
            html_content = self.generate_html(sample_data)
            
            document = QtGui.QTextDocument()
            document.setHtml(html_content)
            
            printer = QtPrintSupport.QPrinter(QtPrintSupport.QPrinter.HighResolution)
            printer.setOutputFormat(QtPrintSupport.QPrinter.PdfFormat)
            printer.setOutputFileName(file_path)
            
            document.print_(printer)
            
            return file_path
            
        except ImportError:
            raise ExportError("PyQt5 required for PDF export")
        except Exception as e:
            raise ExportError(f"Failed to export PDF: {str(e)}") from e
