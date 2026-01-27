# -*- coding: utf-8 -*-
"""
Analysis View - PyQt5 View implementation for Analysis window.
Implements the View in MVP pattern, handling only UI concerns.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QFileDialog, QMessageBox

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.widgets import Cursor, PolygonSelector
import numpy as np

# Import the presenter (would use actual import in production)
# from ..presenters.analysis_presenter import AnalysisPresenter, CalculationType

# Configure matplotlib font
font = {'family': 'arial', 'size': 7}
matplotlib.rc('font', **font)


class AnalysisView(QMainWindow):
    """
    View class for the Analysis window.
    
    Responsibilities:
    - Display UI elements
    - Capture user input
    - Show results and plots
    - Delegate business logic to presenter
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._setup_ui()
        self._setup_matplotlib()
        self._connect_signals()
        
        # Presenter will be injected
        self._presenter = None
    
    def set_presenter(self, presenter) -> None:
        """Inject the presenter (dependency injection)."""
        self._presenter = presenter
    
    # ==================== UI Setup ====================
    
    def _setup_ui(self):
        """Initialize all UI components."""
        self.setWindowTitle("DETERMINATION OF CRITICAL PARAMETERS")
        self.setMinimumSize(1200, 750)
        self.setMaximumSize(1200, 750)
        self.setWindowIcon(QtGui.QIcon("../Img/Telematica.png"))
        
        # Central widget
        self.central_widget = QtWidgets.QWidget(self)
        self.setCentralWidget(self.central_widget)
        
        # Create main layout
        main_layout = QtWidgets.QHBoxLayout(self.central_widget)
        
        # Left panel - Data and controls
        left_panel = self._create_left_panel()
        main_layout.addWidget(left_panel)
        
        # Right panel - Plot and results
        right_panel = self._create_right_panel()
        main_layout.addWidget(right_panel)
        
        # Toolbar
        self._setup_toolbar()
        
        # Initially disable controls
        self._set_controls_enabled(False)
    
    def _create_left_panel(self) -> QtWidgets.QWidget:
        """Create the left panel with input controls."""
        panel = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(panel)
        
        # Sample info group
        sample_group = QtWidgets.QGroupBox("Sample Information")
        sample_layout = QtWidgets.QFormLayout(sample_group)
        
        self.txt_sample_name = QtWidgets.QLineEdit()
        self.txt_mass = QtWidgets.QLineEdit()
        self.txt_mass.setPlaceholderText("Mass (g)")
        self.lbl_date = QtWidgets.QLabel(datetime.now().strftime('%Y-%m-%d'))
        
        sample_layout.addRow("Sample Name:", self.txt_sample_name)
        sample_layout.addRow("Mass:", self.txt_mass)
        sample_layout.addRow("Date:", self.lbl_date)
        
        layout.addWidget(sample_group)
        
        # Data selection group
        data_group = QtWidgets.QGroupBox("Data Selection")
        data_layout = QtWidgets.QFormLayout(data_group)
        
        self.cmb_sheet = QtWidgets.QComboBox()
        self.cmb_column = QtWidgets.QComboBox()
        self.btn_load_sheet = QtWidgets.QPushButton("Load Sheet")
        
        data_layout.addRow("Sheet:", self.cmb_sheet)
        data_layout.addRow("Column:", self.cmb_column)
        data_layout.addRow(self.btn_load_sheet)
        
        layout.addWidget(data_group)
        
        # ZFC/FC range group
        range_group = QtWidgets.QGroupBox("Data Range")
        range_layout = QtWidgets.QGridLayout(range_group)
        
        self.txt_zfc_start = QtWidgets.QLineEdit()
        self.txt_zfc_end = QtWidgets.QLineEdit()
        self.txt_fc_start = QtWidgets.QLineEdit()
        self.txt_fc_end = QtWidgets.QLineEdit()
        
        range_layout.addWidget(QtWidgets.QLabel("ZFC Start:"), 0, 0)
        range_layout.addWidget(self.txt_zfc_start, 0, 1)
        range_layout.addWidget(QtWidgets.QLabel("ZFC End:"), 0, 2)
        range_layout.addWidget(self.txt_zfc_end, 0, 3)
        
        range_layout.addWidget(QtWidgets.QLabel("FC Start:"), 1, 0)
        range_layout.addWidget(self.txt_fc_start, 1, 1)
        range_layout.addWidget(QtWidgets.QLabel("FC End:"), 1, 2)
        range_layout.addWidget(self.txt_fc_end, 1, 3)
        
        layout.addWidget(range_group)
        
        # Calculation controls
        calc_group = QtWidgets.QGroupBox("Calculations")
        calc_layout = QtWidgets.QVBoxLayout(calc_group)
        
        self.cmb_calculation = QtWidgets.QComboBox()
        self.cmb_calculation.addItems(["ZFC", "Tc", "Tirr", "Tco", "ξ", "χ"])
        
        self.btn_calculate = QtWidgets.QPushButton("Calculate")
        self.btn_calculate.setFont(QtGui.QFont("Times New Roman", 12, QtGui.QFont.Bold))
        
        calc_layout.addWidget(self.cmb_calculation)
        calc_layout.addWidget(self.btn_calculate)
        
        layout.addWidget(calc_group)
        
        # Axis limits group
        axis_group = QtWidgets.QGroupBox("Axis Limits")
        axis_layout = QtWidgets.QGridLayout(axis_group)
        
        self.txt_x_min = QtWidgets.QLineEdit()
        self.txt_x_max = QtWidgets.QLineEdit()
        self.txt_y_min = QtWidgets.QLineEdit()
        self.txt_y_max = QtWidgets.QLineEdit()
        self.btn_set_limits = QtWidgets.QPushButton("Set Limits")
        
        axis_layout.addWidget(QtWidgets.QLabel("X Min:"), 0, 0)
        axis_layout.addWidget(self.txt_x_min, 0, 1)
        axis_layout.addWidget(QtWidgets.QLabel("X Max:"), 0, 2)
        axis_layout.addWidget(self.txt_x_max, 0, 3)
        axis_layout.addWidget(QtWidgets.QLabel("Y Min:"), 1, 0)
        axis_layout.addWidget(self.txt_y_min, 1, 1)
        axis_layout.addWidget(QtWidgets.QLabel("Y Max:"), 1, 2)
        axis_layout.addWidget(self.txt_y_max, 1, 3)
        axis_layout.addWidget(self.btn_set_limits, 2, 0, 1, 4)
        
        layout.addWidget(axis_group)
        
        # Data table
        self.table_data = QtWidgets.QTableWidget()
        self.table_data.setMaximumHeight(200)
        layout.addWidget(self.table_data)
        
        # Status indicator
        status_layout = QtWidgets.QHBoxLayout()
        self.lbl_status = QtWidgets.QLabel("No data loaded")
        self.indicator = QtWidgets.QLabel()
        self.indicator.setPixmap(QtGui.QPixmap("../Img/puntorojo.png"))
        self.indicator.setScaledContents(True)
        self.indicator.setMaximumSize(20, 20)
        status_layout.addWidget(self.indicator)
        status_layout.addWidget(self.lbl_status)
        status_layout.addStretch()
        
        layout.addLayout(status_layout)
        layout.addStretch()
        
        return panel
    
    def _create_right_panel(self) -> QtWidgets.QWidget:
        """Create the right panel with plot and results."""
        panel = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(panel)
        
        # Plot area
        self.plot_container = QtWidgets.QWidget()
        self.plot_container.setMinimumSize(700, 500)
        layout.addWidget(self.plot_container)
        
        # Results area
        results_group = QtWidgets.QGroupBox("Results")
        results_layout = QtWidgets.QVBoxLayout(results_group)
        
        self.txt_results = QtWidgets.QTextEdit()
        self.txt_results.setReadOnly(True)
        self.txt_results.setMaximumHeight(150)
        results_layout.addWidget(self.txt_results)
        
        layout.addWidget(results_group)
        
        # Action buttons
        button_layout = QtWidgets.QHBoxLayout()
        
        self.btn_send = QtWidgets.QPushButton("Send to Report")
        self.btn_save_image = QtWidgets.QPushButton("Save Image")
        self.btn_export_csv = QtWidgets.QPushButton("Export CSV")
        self.btn_database = QtWidgets.QPushButton("Database")
        self.btn_reports = QtWidgets.QPushButton("Reports")
        self.btn_zoom = QtWidgets.QPushButton("Zoom")
        
        button_layout.addWidget(self.btn_send)
        button_layout.addWidget(self.btn_save_image)
        button_layout.addWidget(self.btn_export_csv)
        button_layout.addWidget(self.btn_database)
        button_layout.addWidget(self.btn_reports)
        button_layout.addWidget(self.btn_zoom)
        
        layout.addLayout(button_layout)
        
        return panel
    
    def _setup_toolbar(self):
        """Setup the application toolbar."""
        toolbar = self.addToolBar("Main Toolbar")
        
        # Open file action
        self.action_open = QtWidgets.QAction(
            QtGui.QIcon('../Img/openFile.png'), 'Open File', self
        )
        self.action_open.setShortcut('Ctrl+O')
        toolbar.addAction(self.action_open)
        
        # Clean action
        self.action_clean = QtWidgets.QAction(
            QtGui.QIcon('../Img/clean.png'), 'Clean', self
        )
        toolbar.addAction(self.action_clean)
        
        # Help action
        self.action_help = QtWidgets.QAction(
            QtGui.QIcon('../Img/help.png'), 'Help', self
        )
        toolbar.addAction(self.action_help)
        
        # Exit action
        self.action_exit = QtWidgets.QAction(
            QtGui.QIcon('../Img/exit.png'), 'Exit', self
        )
        self.action_exit.setShortcut('Ctrl+Q')
        toolbar.addAction(self.action_exit)
    
    def _setup_matplotlib(self):
        """Setup matplotlib figure and canvas."""
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setParent(self.plot_container)
        self.canvas.setGeometry(0, 0, 700, 500)
        
        self.cursor = None
        self.polygon_selector = None
    
    def _connect_signals(self):
        """Connect UI signals to slots."""
        self.action_open.triggered.connect(self._on_open_file)
        self.action_clean.triggered.connect(self._on_clean)
        self.action_exit.triggered.connect(QtWidgets.qApp.quit)
        
        self.btn_calculate.clicked.connect(self._on_calculate)
        self.btn_set_limits.clicked.connect(self._on_set_limits)
        self.btn_load_sheet.clicked.connect(self._on_load_sheet)
        self.btn_send.clicked.connect(self._on_send_to_report)
        self.btn_save_image.clicked.connect(self._on_save_image)
        self.btn_export_csv.clicked.connect(self._on_export_csv)
        self.btn_zoom.clicked.connect(self._on_zoom)
    
    def _set_controls_enabled(self, enabled: bool):
        """Enable or disable all input controls."""
        controls = [
            self.txt_mass, self.txt_sample_name,
            self.txt_zfc_start, self.txt_zfc_end,
            self.txt_fc_start, self.txt_fc_end,
            self.txt_x_min, self.txt_x_max,
            self.txt_y_min, self.txt_y_max,
            self.cmb_calculation, self.btn_calculate,
            self.btn_set_limits, self.btn_send,
            self.btn_save_image, self.btn_export_csv
        ]
        
        for control in controls:
            control.setEnabled(enabled)
    
    # ==================== Event Handlers ====================
    
    def _on_open_file(self):
        """Handle open file action."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 'Open File', 'c:\\', 'Excel Files (*.xlsx)'
        )
        
        if file_path and self._presenter:
            self._presenter.load_file(file_path)
    
    def _on_clean(self):
        """Handle clean action."""
        self.txt_mass.clear()
        self.txt_sample_name.clear()
        self.txt_zfc_start.clear()
        self.txt_zfc_end.clear()
        self.txt_fc_start.clear()
        self.txt_fc_end.clear()
        self.txt_x_min.clear()
        self.txt_x_max.clear()
        self.txt_y_min.clear()
        self.txt_y_max.clear()
        self.txt_results.clear()
        self.cmb_sheet.clear()
        self.cmb_column.clear()
        self.figure.clear()
        self.canvas.draw()
    
    def _on_calculate(self):
        """Handle calculate button click."""
        if not self._presenter:
            return
        
        calc_type_map = {
            "ZFC": 1,  # CalculationType.ZFC
            "Tc": 2,   # CalculationType.TC
            "Tirr": 3, # CalculationType.TIRR
            "Tco": 4,  # CalculationType.TCO
            "ξ": 5,    # CalculationType.COHERENCE_LENGTH
            "χ": 6,    # CalculationType.DIMENSIONALITY
        }
        
        calc_name = self.cmb_calculation.currentText()
        # In real implementation: self._presenter.perform_calculation(calc_type)
    
    def _on_set_limits(self):
        """Handle set axis limits button click."""
        # Implementation
        pass
    
    def _on_load_sheet(self):
        """Handle load sheet button click."""
        if self._presenter:
            sheet_name = self.cmb_sheet.currentText()
            self._presenter.change_sheet(sheet_name)
    
    def _on_send_to_report(self):
        """Handle send to report button click."""
        pass
    
    def _on_save_image(self):
        """Handle save image button click."""
        pass
    
    def _on_export_csv(self):
        """Handle export CSV button click."""
        pass
    
    def _on_zoom(self):
        """Handle zoom button click."""
        pass
    
    # ==================== Presenter Protocol Implementation ====================
    
    def show_error(self, title: str, message: str) -> None:
        """Show error message dialog."""
        QMessageBox.critical(self, title, message, QMessageBox.Ok)
    
    def show_info(self, title: str, message: str) -> None:
        """Show information message dialog."""
        QMessageBox.information(self, title, message, QMessageBox.Ok)
    
    def update_results(self, text: str) -> None:
        """Update the results text area."""
        self.txt_results.setText(text)
    
    def update_plot(
        self,
        x_data: List,
        y_data: List,
        labels: List[str],
        x_lim: List = None,
        y_lim: List = None,
        cursor: bool = False,
        **kwargs
    ) -> None:
        """Update the plot with new data."""
        self.figure.clear()
        
        colors = ['K', 'G', 'B']
        axes = self.figure.add_subplot(1, 1, 1)
        
        axes.set_title(labels[0] if labels else '')
        axes.set_xlabel(labels[1] if len(labels) > 1 else '')
        axes.set_ylabel(labels[2] if len(labels) > 2 else '')
        
        # Plot each data series
        for i, (x, y) in enumerate(zip(x_data, y_data)):
            color = colors[i % len(colors)]
            if len(np.array(x).shape) > 0:
                axes.scatter(x, y, color=color, s=5)
            else:
                axes.plot(x, y, color=color)
        
        # Set axis limits if provided
        if x_lim:
            axes.set_xlim(x_lim[0], x_lim[1])
        if y_lim:
            axes.set_ylim(y_lim[0], y_lim[1])
        
        # Add cursor if requested
        if cursor:
            self.cursor = Cursor(axes, useblit=True, color='green', linewidth=1)
        
        axes.grid(True)
        self.canvas.draw()
    
    def enable_controls(self, enabled: bool) -> None:
        """Enable or disable UI controls."""
        self._set_controls_enabled(enabled)
    
    def set_data_loaded_indicator(self, loaded: bool) -> None:
        """Update the data loaded indicator."""
        if loaded:
            self.indicator.setPixmap(QtGui.QPixmap("../Img/puntoverde.png"))
            self.lbl_status.setText("Data loaded")
        else:
            self.indicator.setPixmap(QtGui.QPixmap("../Img/puntorojo.png"))
            self.lbl_status.setText("No data loaded")
    
    def populate_sheet_selector(self, sheets: List[str]) -> None:
        """Populate the sheet combo box."""
        self.cmb_sheet.clear()
        self.cmb_sheet.addItems(sheets)
    
    def populate_data_table(self, data) -> None:
        """Populate the data table with DataFrame."""
        if data is None:
            return
        
        self.table_data.setColumnCount(len(data.columns))
        self.table_data.setRowCount(len(data.index))
        self.table_data.setHorizontalHeaderLabels(list(data.columns))
        
        for i in range(len(data.index)):
            for j in range(len(data.columns)):
                item = QtWidgets.QTableWidgetItem(str(data.iloc[i, j]))
                self.table_data.setItem(i, j, item)
    
    def get_input_values(self) -> Dict[str, Any]:
        """Get all current input values."""
        return {
            'sample_name': self.txt_sample_name.text(),
            'mass': self.txt_mass.text(),
            'zfc_start': self.txt_zfc_start.text(),
            'zfc_end': self.txt_zfc_end.text(),
            'fc_start': self.txt_fc_start.text(),
            'fc_end': self.txt_fc_end.text(),
            'x_min': self.txt_x_min.text(),
            'x_max': self.txt_x_max.text(),
            'y_min': self.txt_y_min.text(),
            'y_max': self.txt_y_max.text(),
            'calculation_type': self.cmb_calculation.currentText(),
        }
