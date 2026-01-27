# -*- coding: utf-8 -*-
"""
Analysis Window - Refactored version using MVP pattern.
This class inherits from the generated UI and connects it with the Presenter.
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# Add parent paths for imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR.parent / 'Views'))

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QFileDialog, QMessageBox

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.widgets import Cursor, PolygonSelector
import numpy as np
import pandas as pd

# Import generated UI
from ventana_data import Ui_VentanaTco

# Import refactored modules
from config.constants import APP_CONFIG, PHYSICAL_CONSTANTS
from services.data_loader import ExcelDataLoader, DataLoadError
from services.database_service import SuperconductorRepository
from utils.validators import InputValidator, ZFCInputValidator
from models.superconductor import SuperconductorSample, ExperimentalData
from models.calculations.critical_temperature import CriticalTemperatureCalculator
from models.calculations.coherence_length import CoherenceLengthCalculator

# Configure matplotlib
font = {'family': 'arial', 'size': 7}
matplotlib.rc('font', **font)


class AnalysisWindow(QMainWindow, Ui_VentanaTco):
    """
    Analysis Window implementing MVP View.
    
    Inherits from PyQt5 generated UI and implements the view logic
    while delegating business logic to services and calculators.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        
        # Initialize services
        self._data_loader = ExcelDataLoader()
        self._temp_calculator = CriticalTemperatureCalculator()
        self._coherence_calculator = CoherenceLengthCalculator()
        self._repository = SuperconductorRepository()
        self._validator = InputValidator()
        
        # Initialize state
        self._current_sample = SuperconductorSample()
        self._experimental_data = ExperimentalData()
        self._setup_state()
        
        # Setup UI
        self._setup_window()
        self._setup_matplotlib()
        self._setup_toolbar()
        self._connect_signals()
        self._disable_controls()
        
        self.show()
    
    # ==================== Initialization ====================
    
    def _setup_state(self):
        """Initialize internal state variables."""
        self._position_x = None
        self._position_y = None
        self._grafica = []
        self._point_x = []
        self._point_y = []
        self._size_x = []
        self._size_y = []
        self._delta_t = []
        self._temperatura_reducida = []
        self._delta_t_cuadrado = None
        self._s = None
        self._pendiente_tco = None
        self._intercepto = None
        self._move_cursor = None
        self._cursor = None
        
        # Regression data for CSV export
        self._regresionx_p = None
        self._regresionx_p1 = None
        self._regresiony_p = None
        self._regresiony_p1 = None
        self._zfc_data = None
        self._fc_data = None
        self._pos_delta_t2 = None
        self._log_temperatura = None
        self._inv_delta = None
    
    def _setup_window(self):
        """Configure main window properties."""
        self.setWindowTitle(APP_CONFIG.APP_TITLE)
        self.setMinimumSize(*APP_CONFIG.ANALYSIS_WINDOW_SIZE)
        self.setMaximumSize(*APP_CONFIG.ANALYSIS_WINDOW_SIZE)
        self.setWindowIcon(QtGui.QIcon(APP_CONFIG.ICON_PATH))
        
        # Set date
        self.fecha.setText(datetime.now().strftime('%Y-%m-%d'))
        
        # Configure calculation options
        self.aboveTco_2.clear()
        self.aboveTco_2.addItems(["ZFC", "Tc", "Tirr", "Tco", "\u03BE", "\u03C7"])
    
    def _setup_matplotlib(self):
        """Setup matplotlib figure and canvas."""
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setParent(self.graphicsView)
        self.canvas.setGeometry(0, 0, self.graphicsView.width(), self.graphicsView.height())
    
    def _setup_toolbar(self):
        """Setup application toolbar."""
        # Exit action
        exit_action = QtWidgets.QAction(
            QtGui.QIcon('../Img/exit.png'), 'Exit', self
        )
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(QtWidgets.qApp.quit)
        
        # Open file action
        open_action = QtWidgets.QAction(
            QtGui.QIcon('../Img/openFile.png'), 'Open File', self
        )
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self._on_open_file)
        
        # Help action
        help_action = QtWidgets.QAction(
            QtGui.QIcon('../Img/help.png'), 'Help', self
        )
        help_action.triggered.connect(self._on_help)
        
        # Clean action
        clean_action = QtWidgets.QAction(
            QtGui.QIcon('../Img/clean.png'), 'Clean Window', self
        )
        clean_action.triggered.connect(self._on_clean)
        
        # Add to toolbar
        self.toolbar = self.addToolBar('Main')
        self.toolbar.addAction(open_action)
        self.toolbar.addAction(clean_action)
        self.toolbar.addAction(help_action)
        self.toolbar.addAction(exit_action)
    
    def _connect_signals(self):
        """Connect UI signals to handlers."""
        # Main actions
        self.calcular.clicked.connect(self._on_calculate)
        self.Button_Set.clicked.connect(self._on_set_axis_limits)
        self.Button_Zoom.clicked.connect(self._on_zoom)
        self.buttonloaded.clicked.connect(self._on_load_sheet)
        self.savePicture.clicked.connect(self._on_save_picture)
        self.exportcsv.clicked.connect(self._on_export_csv)
        self.btnenviar.clicked.connect(self._on_send_to_report)
        self.dataBase.clicked.connect(self._on_open_database)
        self.reportes.clicked.connect(self._on_open_reports)
    
    def _disable_controls(self):
        """Disable all input controls initially."""
        controls = [
            self.Button_Set, self.calcular, self.exportcsv, self.Masa,
            self.Tinicial, self.Tinitial, self.Tinitial1, self.Tend,
            self.Tend1, self.buttonloaded, self.Muestra, self.savePicture,
            self.Tfinal, self.Minicial, self.Mfinal, self.Datoinicialzfc,
            self.Datofinalzfc, self.Datoinicialfc, self.Datofinalfc,
            self.Distanciainterplanar, self.size_x_min, self.size_x_max,
            self.size_y_min, self.size_y_max, self.aboveTco_2,
            self.tco0, self.tco1, self.tco2
        ]
        for control in controls:
            control.setEnabled(False)
    
    def _enable_controls(self):
        """Enable controls after data is loaded."""
        controls = [
            self.Button_Set, self.calcular, self.exportcsv, self.Masa,
            self.Tinicial, self.Tinitial, self.Tinitial1, self.Tend,
            self.Tend1, self.buttonloaded, self.Muestra, self.savePicture,
            self.Tfinal, self.Minicial, self.Mfinal, self.Datoinicialzfc,
            self.Datofinalzfc, self.Datoinicialfc, self.Datofinalfc,
            self.Distanciainterplanar, self.size_x_min, self.size_x_max,
            self.size_y_min, self.size_y_max, self.aboveTco_2
        ]
        for control in controls:
            control.setEnabled(True)
    
    # ==================== Event Handlers ====================
    
    def _on_open_file(self):
        """Handle file open action."""
        self._clear_inputs()
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, 'Open File', 'c:\\', 'Excel Files (*.xlsx)'
        )
        
        if not file_path:
            self.show_message("warning", "Message", "Must upload a file")
            return
        
        try:
            sheet_names, dataframe = self._data_loader.load_file(file_path)
            
            # Update experimental data
            self._experimental_data.dataframe = dataframe
            self._experimental_data.sheet_names = sheet_names
            self._experimental_data.current_sheet = sheet_names[0]
            
            # Update UI
            self.field.clear()
            self.field.addItems(sheet_names)
            self.column.clear()
            self.column.addItems(list(dataframe.columns))
            
            # Populate table
            self._populate_data_table(dataframe)
            
            # Enable controls and update indicator
            self._enable_controls()
            self.loaded.setPixmap(QtGui.QPixmap("../Img/puntoverde.png"))
            
        except DataLoadError as e:
            self.show_message("error", "Load Error", str(e))
    
    def _on_load_sheet(self):
        """Handle sheet change."""
        sheet_name = self.field.currentText()
        
        try:
            dataframe = self._data_loader.parse_sheet(sheet_name)
            self._experimental_data.dataframe = dataframe
            self._experimental_data.current_sheet = sheet_name
            self._populate_data_table(dataframe)
            
        except DataLoadError as e:
            self.show_message("error", "Error", str(e))
    
    def _on_clean(self):
        """Handle clean action."""
        self._clear_inputs()
        self.figure.clear()
        self.canvas.draw()
    
    def _on_calculate(self):
        """Handle calculate button - dispatch to appropriate calculator."""
        calc_type = self.aboveTco_2.currentText().strip()
        
        calculators = {
            "ZFC": self._calculate_zfc,
            "Tc": self._calculate_tc,
            "Tirr": self._calculate_tirr,
            "Tco": self._calculate_tco,
            "\u03BE": self._calculate_coherence_length,
            "\u03C7": self._calculate_dimensionality,
        }
        
        calculator = calculators.get(calc_type)
        if calculator:
            calculator()
    
    def _on_set_axis_limits(self):
        """Handle set axis limits button."""
        if not self._validate_axis_limits():
            self.show_message("warning", "Warning", "Enter all axis limits")
            return
        
        self._size_x = [
            float(self.size_x_min.text()),
            float(self.size_x_max.text())
        ]
        self._size_y = [
            float(self.size_y_min.text()),
            float(self.size_y_max.text())
        ]
        
        # Determine if cursor needed
        calc_type = self.aboveTco_2.currentText().strip()
        needs_cursor = calc_type in ["Tirr", "Tco", "\u03BE"]
        
        self._plot(
            self._position_x, self._position_y, self._grafica,
            x_lim=self._size_x, y_lim=self._size_y,
            cursor=needs_cursor,
            data_aux_x=self._point_x, data_aux_y=self._point_y
        )
    
    def _on_zoom(self):
        """Handle zoom button - open plot in new window."""
        x = np.array(self._position_x)
        y = np.array(self._position_y)
        colors = ['K', 'B', 'G']
        
        figure = plt.figure(figsize=(8, 5))
        axes = figure.add_subplot(1, 1, 1)
        
        if len(x.shape) > 1:
            for i in range(x.shape[0]):
                axes.scatter(x[i], y[i], color=colors[i], s=5)
        else:
            axes.plot(x, y)
        
        plt.show()
    
    def _on_save_picture(self):
        """Handle save picture button."""
        calc_type = self.aboveTco_2.currentText().strip()
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, 'Export to Picture', calc_type,
            "PNG Files (*.png);;All Files (*)"
        )
        
        if file_path:
            plt.savefig(file_path, bbox_inches='tight')
            self.show_message("info", "Export to Picture", "Picture exported successfully")
        else:
            self.show_message("error", "Export to Picture", "No file selected")
    
    def _on_export_csv(self):
        """Handle CSV export button."""
        from src.services.export_service import CSVExporter
        
        calc_type = self.aboveTco_2.currentText().strip()
        exporter = CSVExporter()
        
        # Get appropriate data based on calculation type
        data = self._get_export_data(calc_type)
        
        if data is None:
            self.show_message("error", "Export", "No data to export")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, 'Save CSV', f'../Archivos_csv/{calc_type}.csv',
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                exporter.export(data, file_path)
                self.show_message("info", "Export", "Data exported successfully")
            except Exception as e:
                self.show_message("error", "Export Error", str(e))
    
    def _on_send_to_report(self):
        """Handle send to report button."""
        # Update report window with current sample data
        if hasattr(self, 'enviar'):
            sample = self._current_sample
            
            self.enviar.tableaboveTco.setItem(1, 0, QtWidgets.QTableWidgetItem(sample.name))
            self.enviar.tableaboveTco.setItem(1, 1, QtWidgets.QTableWidgetItem(f"{sample.tc:.2f}"))
            self.enviar.tableaboveTco.setItem(1, 2, QtWidgets.QTableWidgetItem(f"{sample.tirr:.2f}"))
            self.enviar.tableaboveTco.setItem(1, 3, QtWidgets.QTableWidgetItem(f"{sample.tco:.2f}"))
            self.enviar.tableaboveTco.setItem(1, 4, QtWidgets.QTableWidgetItem(f"{sample.dimensionality:.2f}"))
            self.enviar.tableaboveTco.setItem(1, 5, QtWidgets.QTableWidgetItem(f"{sample.asl:.2E}"))
            self.enviar.tableaboveTco.setItem(1, 6, QtWidgets.QTableWidgetItem(f"{sample.bld:.2E}"))
            self.enviar.tableaboveTco.setItem(1, 7, QtWidgets.QTableWidgetItem(f"{sample.coherence_length_ab:.2E}"))
            self.enviar.tableaboveTco.setItem(1, 8, QtWidgets.QTableWidgetItem(f"{sample.coherence_length_c:.2E}"))
            self.enviar.tableaboveTco.setItem(1, 9, QtWidgets.QTableWidgetItem(f"{sample.gamma:.2E}"))
            self.enviar.tableaboveTco.setItem(1, 10, QtWidgets.QTableWidgetItem(sample.date.strftime('%Y-%m-%d')))
            
            # Update enviar model
            self.enviar.muestra = sample.name
            self.enviar.Tc = f"{sample.tc:.2f}"
            self.enviar.Tirr = f"{sample.tirr:.2f}"
            self.enviar.Tco = f"{sample.tco:.2f}"
            self.enviar.dimensionalidad = f"{sample.dimensionality:.2f}"
            self.enviar.Asl = f"{sample.asl:.2E}"
            self.enviar.Bld = f"{sample.bld:.2E}"
            self.enviar.longitud_coerencia_ab = f"{sample.coherence_length_ab:.2E}"
            self.enviar.longitud_coerencia_c = f"{sample.coherence_length_c:.2E}"
            self.enviar.gamma = f"{sample.gamma:.2E}"
            self.enviar.Fecha = sample.date.strftime('%Y-%m-%d')
    
    def _on_open_database(self):
        """Handle database button."""
        from Reportes import windowsDatabase
        self.reportesdatos = windowsDatabase()
        self.reportesdatos.exec_()
    
    def _on_open_reports(self):
        """Handle reports button."""
        if hasattr(self, 'enviar'):
            self.enviar.show()
    
    def _on_help(self):
        """Handle help button."""
        from ventana_help import Ventana_help
        self.ventana = Ventana_help()
        self.ventana.exec_()
    
    # ==================== Calculation Methods ====================
    
    def _calculate_zfc(self):
        """Calculate and plot ZFC magnetization curve."""
        self._clear_tco_options()
        self._clear_axis_inputs()
        
        # Validate inputs
        if not self._validate_zfc_inputs():
            return
        
        try:
            mass = float(self.Masa.text())
            start = int(self.Datoinicialzfc.text())
            end = int(self.Datofinalzfc.text())
            
            self._current_sample.name = self.Muestra.text()
            self._current_sample.mass = mass
            
            # Calculate magnetization using data model
            df = self._experimental_data.dataframe
            magnetization = df['Moment (emu)'] / mass
            df['Magnetizacion'] = magnetization
            
            # Extract data range
            data = df[start:end][['Temperature (K)', 'Magnetizacion']]
            self._position_x = data['Temperature (K)']
            self._position_y = data['Magnetizacion']
            
            # Store for export
            self._zfc_data = data.copy()
            
            # Plot
            self._grafica = ['', 'T (K)', 'M (emu/g)']
            self._plot(self._position_x, self._position_y, self._grafica)
            
        except ValueError:
            self.show_message("error", "Error", "Enter valid numeric values")
    
    def _calculate_tc(self):
        """Calculate critical temperature using linear regression."""
        self._clear_tco_options()
        self._clear_axis_inputs()
        
        if not self._validate_tc_inputs():
            return
        
        try:
            mass = float(self.Masa.text())
            t_initial = int(self.Tinitial.text())
            t_initial1 = int(self.Tinitial1.text())
            t_end = int(self.Tend.text())
            t_end1 = int(self.Tend1.text())
            t_inicial = float(self.Tinicial.text())
            t_final = float(self.Tfinal.text())
            m_inicial = float(self.Minicial.text())
            m_final = float(self.Mfinal.text())
            start = int(self.Datoinicialzfc.text())
            end = int(self.Datofinalzfc.text())
            
            df = self._experimental_data.dataframe
            magnetization = df['Moment (emu)'] / mass
            df['Magnetizacion'] = magnetization
            
            temperature = df['Temperature (K)']
            
            # Use calculator
            tc, regression_1, regression_2 = self._temp_calculator.calculate_tc(
                temperature, magnetization,
                range_1=(t_initial1, t_end1),
                range_2=(t_initial, t_end),
                t_range=(t_inicial, t_final),
                m_range=(m_inicial, m_final)
            )
            
            self._current_sample.tc = tc
            
            # Prepare plot data
            self._position_x = [
                df[start:end]['Temperature (K)'].to_numpy(),
                regression_1.x_predicted,
                regression_2.x_predicted
            ]
            self._position_y = [
                df[start:end]['Magnetizacion'].to_numpy(),
                regression_1.y_predicted,
                regression_2.y_predicted
            ]
            
            # Store for export
            self._regresionx_p = regression_1.x_predicted
            self._regresiony_p = regression_1.y_predicted
            self._regresionx_p1 = regression_2.x_predicted
            self._regresiony_p1 = regression_2.y_predicted
            
            # Plot
            self._grafica = ['', 'T (K)', 'M (emu/g)']
            self._plot(self._position_x, self._position_y, self._grafica)
            
            # Show result
            self.resultados.setText(f"Tc = {tc:.3f} K")
            
        except ValueError:
            self.show_message("error", "Error", "Enter valid numeric values")
    
    def _calculate_tirr(self):
        """Calculate irreversibility temperature from ZFC/FC curves."""
        self._clear_tco_options()
        self._clear_axis_inputs()
        
        if not self._validate_tirr_inputs():
            return
        
        try:
            mass = float(self.Masa.text())
            fc_start = int(self.Datoinicialfc.text())
            fc_end = int(self.Datofinalfc.text())
            zfc_start = int(self.Datoinicialzfc.text())
            zfc_end = int(self.Datofinalzfc.text())
            
            df = self._experimental_data.dataframe
            magnetization = df['Moment (emu)'] / mass
            df['Magnetizacion'] = magnetization
            
            # Extract ZFC and FC data
            self._zfc_data = df[zfc_start:zfc_end][['Temperature (K)', 'Magnetizacion']]
            self._fc_data = df[fc_start:fc_end][['Temperature (K)', 'Magnetizacion']]
            
            self._position_x = [
                self._fc_data['Temperature (K)'],
                self._zfc_data['Temperature (K)']
            ]
            self._position_y = [
                self._fc_data['Magnetizacion'],
                self._zfc_data['Magnetizacion']
            ]
            
            # Plot with cursor for selection
            self._grafica = ['', 'T (K)', 'M (emu/g)']
            self._plot(self._position_x, self._position_y, self._grafica, cursor=True)
            
        except ValueError:
            self.show_message("error", "Error", "Enter valid numeric values")
    
    def _calculate_tco(self):
        """Calculate onset critical temperature."""
        self.tco0.setEnabled(True)
        self.tco1.setEnabled(True)
        self.tco2.setEnabled(True)
        self._clear_axis_inputs()
        
        if not self._validate_tco_inputs():
            return
        
        try:
            mass = float(self.Masa.text())
            start = int(self.Datoinicialzfc.text())
            end = int(self.Datofinalzfc.text())
            
            df = self._experimental_data.dataframe
            temperature = df['Temperature (K)']
            magnetization = df['Moment (emu)'] / mass
            df['Magnetizacion'] = magnetization
            
            susceptibility = magnetization / df['Magnetic Field (Oe)']
            inv_susceptibility = 1 / susceptibility
            
            if self.tco0.isChecked():
                self._position_x = [temperature[start:end]]
                self._position_y = [inv_susceptibility[start:end]]
                self._grafica = ['', 'T (K)', '1/\u03C7']
                self._plot(self._position_x, self._position_y, self._grafica, cursor=True)
            
            elif self.tco1.isChecked() and self._pendiente_tco is not None:
                x_normal = self._pendiente_tco * temperature[start:end] + self._intercepto
                inv_x_normal = 1 / x_normal
                delta_x = susceptibility - inv_x_normal
                self._delta_t = temperature[start:end] / delta_x
                
                self._position_x = [temperature[start:len(inv_x_normal)], temperature[start:len(inv_x_normal)]]
                self._position_y = [susceptibility[start:len(inv_x_normal)], inv_x_normal[start:len(inv_x_normal)]]
                self._grafica = ['', 'T (K)', '\u03C7 (emu/gOe)']
                self._plot(self._position_x, self._position_y, self._grafica)
            
            elif self.tco2.isChecked() and hasattr(self, '_delta_t'):
                delta_m = magnetization - (df['Magnetic Field (Oe)'] / (self._pendiente_tco * temperature + self._intercepto))
                delta_x2 = delta_m / df['Magnetic Field (Oe)']
                delta_t2 = temperature[start:end] / delta_x2[start:end]
                self._pos_delta_t2 = -1 * delta_t2
                
                self._position_x = [temperature[start:end]]
                self._position_y = [self._pos_delta_t2]
                self._grafica = ['', 'T (K)', '-T/\u0394\u03C7 (K)']
                self._plot(self._position_x, self._position_y, self._grafica, cursor=True)
                
        except ValueError:
            self.show_message("error", "Error", "Enter valid numeric values")
    
    def _calculate_coherence_length(self):
        """Calculate coherence lengths from magnetic fluctuations."""
        self._clear_tco_options()
        self._clear_axis_inputs()
        
        if self._current_sample.tco == 0:
            self.show_message("warning", "Warning", "Calculate Tco first")
            return
        
        if not self.Distanciainterplanar.text():
            self.show_message("warning", "Warning", "Enter interplanar distance")
            return
        
        try:
            start = int(self.Datoinicialzfc.text())
            end = int(self.Datofinalzfc.text())
            s = float(self.Distanciainterplanar.text())
            self._s = s
            
            df = self._experimental_data.dataframe
            temperature = df[start:end]['Temperature (K)']
            
            tco = self._current_sample.tco
            reduced_temp = (temperature - tco) / tco
            self._temperatura_reducida = reduced_temp
            
            if hasattr(self, '_delta_t'):
                delta_t_squared = self._delta_t[start:end] ** 2
                self._delta_t_cuadrado = delta_t_squared
                
                self._position_x = [reduced_temp[2:260]]
                self._position_y = [delta_t_squared[2:260]]
                self._grafica = ['', '(T-Tco)/Tco', '(T/\u0394\u03C7)²']
                self._plot(self._position_x, self._position_y, self._grafica, cursor=True)
                
        except ValueError:
            self.show_message("error", "Error", "Enter valid numeric values")
    
    def _calculate_dimensionality(self):
        """Calculate dimensionality parameter."""
        self._clear_tco_options()
        self._clear_axis_inputs()
        
        if self._current_sample.tco == 0 or len(self._temperatura_reducida) == 0:
            self.show_message("warning", "Warning", "Calculate Tco and coherence length first")
            return
        
        try:
            delta_inv = -1 * self._delta_t
            delta_inv = delta_inv.dropna()
            aux_delta = delta_inv.to_numpy()
            
            # Filter negative and zero values
            mask_positive = (aux_delta > 0) & (self._temperatura_reducida.to_numpy() > 0)
            
            temp_delta = aux_delta[mask_positive]
            temp_reducida = self._temperatura_reducida.to_numpy()[mask_positive]
            
            log_delta = np.log10(temp_delta)
            inv_log_delta = -1 * log_delta
            log_temperatura_reducida = np.log10(temp_reducida)
            
            self._log_temperatura = log_temperatura_reducida
            self._inv_delta = inv_log_delta
            
            self._position_x = [log_temperatura_reducida]
            self._position_y = [inv_log_delta]
            self._grafica = ['', 'Log(T-Tc0)/Tc0', 'Log(-\u0394\u03C7/T)']
            self._plot(self._position_x, self._position_y, self._grafica, cursor=True)
            
        except Exception as e:
            self.show_message("error", "Error", str(e))
    
    # ==================== Cursor Handling ====================
    
    def _on_cursor_move(self, event):
        """Handle cursor/polygon selection events."""
        if self._cursor:
            self._cursor.onmove(event)
        
        if event.xdata and event.ydata:
            if len(self._point_y) < 2:
                self._point_x = np.append(self._point_x, event.xdata)
                self._point_y = np.append(self._point_y, event.ydata)
                
                calc_type = self.aboveTco_2.currentText().strip()
                
                if calc_type == "Tirr":
                    self._current_sample.tirr = float(self._point_x[0])
                    self.resultados.setText(f"Tirr = {self._current_sample.tirr:.3f} K")
            
            if len(self._point_y) == 2:
                calc_type = self.aboveTco_2.currentText().strip()
                
                if calc_type == "Tco":
                    self._process_tco_selection()
                elif calc_type == "\u03C7":
                    self._process_dimensionality_selection()
                elif calc_type == "\u03BE":
                    self._process_coherence_selection()
                
                # Reset points and redraw
                self._plot(
                    self._position_x, self._position_y, self._grafica,
                    cursor=True,
                    data_aux_x=self._point_x, data_aux_y=self._point_y,
                    x_lim=self._size_x, y_lim=self._size_y
                )
                self._point_x = []
                self._point_y = []
    
    def _process_tco_selection(self):
        """Process Tco from two selected points."""
        tco, slope, intercept = self._temp_calculator.calculate_tco_from_linear_fit(
            (self._point_x[0], self._point_y[0]),
            (self._point_x[1], self._point_y[1])
        )
        
        self._current_sample.tco = tco
        
        if self.tco0.isChecked():
            self._pendiente_tco = slope
            self._intercepto = intercept
            self.resultados.setText(f"Slope: {slope}\nIntercept: {intercept}")
        else:
            self.resultados.setText(f"Tco = {tco:.3f} K")
    
    def _process_dimensionality_selection(self):
        """Process dimensionality from two selected points."""
        slope = (self._point_y[0] - self._point_y[1]) / (self._point_x[0] - self._point_x[1])
        self._current_sample.dimensionality = slope
        self.resultados.setText(f"\u03C7 = {slope:.3f}")
    
    def _process_coherence_selection(self):
        """Process coherence length from selected region."""
        aux_x = sorted(self._point_x)
        
        # Find data within selected region
        x_arr = np.array(self._position_x)
        y_arr = np.array(self._position_y)
        
        mask = (x_arr[0] > aux_x[0]) & (x_arr[0] < aux_x[1])
        selected_x = x_arr[0][mask]
        selected_y = y_arr[0][mask]
        
        if len(selected_x) > 2:
            result = self._coherence_calculator.calculate_from_fluctuations(
                selected_x, selected_y, self._s
            )
            
            self._current_sample.asl = result.asl
            self._current_sample.bld = result.bld
            self._current_sample.coherence_length_ab = result.coherence_ab
            self._current_sample.coherence_length_c = result.coherence_c
            self._current_sample.gamma = result.gamma
            
            self.resultados.setText(
                f"Asl = {result.asl:.3E}\n"
                f"Bld = {result.bld:.3E}\n"
                f"\u03BEab = {result.coherence_ab:.3E}\n"
                f"\u03BEc = {result.coherence_c:.3E}\n"
                f"\u03B3 = {result.gamma:.3f}"
            )
    
    # ==================== Plotting ====================
    
    def _plot(self, x, y, labels, x_lim=None, y_lim=None, cursor=False, data_aux_x=None, data_aux_y=None):
        """
        Plot data with optional cursor support.
        
        Args:
            x: X data (single array or list of arrays)
            y: Y data (single array or list of arrays)
            labels: [title, xlabel, ylabel]
            x_lim: X axis limits [min, max]
            y_lim: Y axis limits [min, max]
            cursor: Enable cursor for point selection
            data_aux_x: Auxiliary X data for overlay
            data_aux_y: Auxiliary Y data for overlay
        """
        self.figure.clear()
        
        x = np.array(x) if not isinstance(x, np.ndarray) else x
        y = np.array(y) if not isinstance(y, np.ndarray) else y
        colors = ['K', 'G', 'B']
        
        axes = self.figure.add_subplot(1, 1, 1)
        axes.set_title(labels[0] if labels else '')
        axes.set_xlabel(labels[1] if len(labels) > 1 else '')
        axes.set_ylabel(labels[2] if len(labels) > 2 else '')
        
        # Setup cursor if needed
        if cursor:
            self._cursor = Cursor(axes, useblit=True, color='green', linewidth=1)
            self._move_cursor = self.canvas.mpl_connect('button_press_event', self._on_cursor_move)
            
            calc_type = self.aboveTco_2.currentText().strip()
            if calc_type in ["Tirr", "\u03C7"] or (calc_type == "Tco" and (self.tco2.isChecked() or self.tco0.isChecked())):
                self._move_cursor = PolygonSelector(
                    axes, self._on_cursor_move,
                    props={'color': 'gray'}
                )
        else:
            if self._move_cursor:
                self.canvas.mpl_disconnect(self._move_cursor)
        
        # Set axis limits
        if x_lim and len(x_lim) == 2:
            axes.set_xlim(x_lim[0], x_lim[1])
        if y_lim and len(y_lim) == 2:
            axes.set_ylim(y_lim[0], y_lim[1])
        
        # Plot data
        if len(x.shape) > 1:
            for i in range(x.shape[0]):
                axes.scatter(x[i], y[i], color=colors[i % len(colors)], s=5)
        else:
            axes.plot(x, y)
        
        # Plot auxiliary data if provided
        if data_aux_x is not None and len(data_aux_x) > 0:
            axes.plot(data_aux_x, data_aux_y, '-o', color='orange')
        
        axes.grid(True)
        self.canvas.draw()
    
    # ==================== Helper Methods ====================
    
    def _clear_inputs(self):
        """Clear all input fields."""
        inputs = [
            self.Masa, self.Muestra, self.Tinicial, self.Tfinal,
            self.Minicial, self.Mfinal, self.Datoinicialzfc,
            self.Datofinalzfc, self.Datoinicialfc, self.Datofinalfc,
            self.Distanciainterplanar, self.size_x_min, self.size_x_max,
            self.size_y_min, self.size_y_max
        ]
        for inp in inputs:
            inp.clear()
        
        self.field.clear()
        self.column.clear()
    
    def _clear_axis_inputs(self):
        """Clear axis limit inputs."""
        self.size_x_min.clear()
        self.size_x_max.clear()
        self.size_y_min.clear()
        self.size_y_max.clear()
        self._size_x.clear()
        self._size_y.clear()
    
    def _clear_tco_options(self):
        """Disable Tco radio buttons."""
        self.tco0.setEnabled(False)
        self.tco1.setEnabled(False)
        self.tco2.setEnabled(False)
    
    def _validate_axis_limits(self) -> bool:
        """Validate all axis limit inputs are filled."""
        return all([
            self.size_x_min.text(),
            self.size_x_max.text(),
            self.size_y_min.text(),
            self.size_y_max.text()
        ])
    
    def _validate_zfc_inputs(self) -> bool:
        """Validate ZFC calculation inputs."""
        if not self.Datoinicialzfc.text() or not self.Datofinalzfc.text():
            self.show_message("warning", "Message", "Fill all ZFC fields")
            return False
        if not self.Masa.text():
            self.show_message("warning", "Message", "Enter mass value")
            return False
        if not self.Muestra.text():
            self.show_message("warning", "Message", "Enter sample name")
            return False
        return True
    
    def _validate_tc_inputs(self) -> bool:
        """Validate Tc calculation inputs."""
        required = [
            self.Tinicial, self.Tfinal, self.Minicial, self.Mfinal,
            self.Datoinicialzfc, self.Datofinalzfc, self.Tinitial,
            self.Tinitial1, self.Tend, self.Tend1, self.Masa
        ]
        if not all(field.text() for field in required):
            self.show_message("warning", "Tc", "Fill all required fields")
            return False
        return True
    
    def _validate_tirr_inputs(self) -> bool:
        """Validate Tirr calculation inputs."""
        required = [
            self.Datoinicialfc, self.Datofinalfc,
            self.Datoinicialzfc, self.Datofinalzfc, self.Masa
        ]
        if not all(field.text() for field in required):
            self.show_message("warning", "Tirr", "Fill all ZFC/FC fields")
            return False
        return True
    
    def _validate_tco_inputs(self) -> bool:
        """Validate Tco calculation inputs."""
        if not self.Datoinicialzfc.text() or not self.Datofinalzfc.text():
            self.show_message("warning", "Tco", "Fill ZFC fields")
            return False
        if not self.Masa.text():
            self.show_message("warning", "Tco", "Enter mass value")
            return False
        return True
    
    def _populate_data_table(self, dataframe: pd.DataFrame):
        """Populate the data table with DataFrame content."""
        self.TableDataset.setColumnCount(len(dataframe.columns))
        self.TableDataset.setRowCount(len(dataframe.index))
        
        for i in range(len(dataframe.index)):
            for j in range(len(dataframe.columns)):
                item = QtWidgets.QTableWidgetItem(str(dataframe.iloc[i, j]))
                self.TableDataset.setItem(i, j, item)
    
    def _get_export_data(self, calc_type: str) -> Optional[pd.DataFrame]:
        """Get data for export based on calculation type."""
        if calc_type == "ZFC" and self._zfc_data is not None:
            return self._zfc_data
        elif calc_type == "Tc" and self._regresionx_p is not None:
            return pd.DataFrame({
                'Temperature (K)': self._position_x[0],
                'Magnetization': self._position_y[0],
                'Regression X1': self._regresionx_p,
                'Regression Y1': self._regresiony_p,
                'Regression X2': self._regresionx_p1,
                'Regression Y2': self._regresiony_p1
            })
        # Add more cases as needed...
        return None
    
    def show_message(self, msg_type: str, title: str, message: str):
        """Show a message dialog."""
        if msg_type == "error":
            QMessageBox.critical(self, title, message, QMessageBox.Ok)
        elif msg_type == "warning":
            QMessageBox.warning(self, title, message, QMessageBox.Ok)
        else:
            QMessageBox.information(self, title, message, QMessageBox.Ok)


# Entry point
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    window = AnalysisWindow()
    sys.exit(app.exec_())
