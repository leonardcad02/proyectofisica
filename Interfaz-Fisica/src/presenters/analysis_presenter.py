# -*- coding: utf-8 -*-
"""
Analysis Presenter - Implements MVP pattern for the Analysis window.
Connects View (UI) with Model (business logic) and handles user interactions.
"""
from typing import Optional, Tuple, List
from enum import Enum, auto

import numpy as np

from ..models.superconductor import SuperconductorSample, ExperimentalData
from ..models.calculations.critical_temperature import CriticalTemperatureCalculator
from ..models.calculations.coherence_length import CoherenceLengthCalculator
from ..services.data_loader import ExcelDataLoader, DataLoadError
from ..services.database_service import SuperconductorRepository
from ..utils.validators import ZFCInputValidator, InputValidator


class CalculationType(Enum):
    """Available calculation types."""
    ZFC = auto()
    TC = auto()
    TIRR = auto()
    TCO = auto()
    COHERENCE_LENGTH = auto()
    DIMENSIONALITY = auto()


class AnalysisPresenterProtocol:
    """Protocol defining the view interface that the presenter expects."""
    
    def show_error(self, title: str, message: str) -> None:
        """Show an error message to the user."""
        pass
    
    def show_info(self, title: str, message: str) -> None:
        """Show an information message to the user."""
        pass
    
    def update_results(self, text: str) -> None:
        """Update the results display."""
        pass
    
    def update_plot(self, x_data: list, y_data: list, labels: list, **kwargs) -> None:
        """Update the plot with new data."""
        pass
    
    def enable_controls(self, enabled: bool) -> None:
        """Enable or disable UI controls."""
        pass
    
    def set_data_loaded_indicator(self, loaded: bool) -> None:
        """Set the data loaded indicator."""
        pass
    
    def populate_sheet_selector(self, sheets: List[str]) -> None:
        """Populate the sheet selector with available sheets."""
        pass
    
    def populate_data_table(self, data) -> None:
        """Populate the data table with loaded data."""
        pass
    
    def get_input_values(self) -> dict:
        """Get all input values from the UI."""
        pass


class AnalysisPresenter:
    """
    Presenter for the Analysis window following MVP pattern.
    
    Responsibilities:
    - Coordinate between View and Model
    - Handle user input validation
    - Orchestrate calculations
    - Format results for display
    """
    
    def __init__(self, view: AnalysisPresenterProtocol):
        """
        Initialize the presenter.
        
        Args:
            view: View instance implementing AnalysisPresenterProtocol
        """
        self._view = view
        
        # Initialize services and calculators
        self._data_loader = ExcelDataLoader()
        self._temp_calculator = CriticalTemperatureCalculator()
        self._coherence_calculator = CoherenceLengthCalculator()
        self._repository = SuperconductorRepository()
        self._validator = InputValidator()
        self._zfc_validator = ZFCInputValidator()
        
        # State
        self._current_sample = SuperconductorSample()
        self._experimental_data = ExperimentalData()
    
    def load_file(self, file_path: str) -> bool:
        """
        Load an Excel data file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if loaded successfully
        """
        if not file_path:
            self._view.show_error("Error", "No file selected.")
            return False
        
        try:
            sheet_names, dataframe = self._data_loader.load_file(file_path)
            
            # Update experimental data
            self._experimental_data.dataframe = dataframe
            self._experimental_data.sheet_names = sheet_names
            self._experimental_data.current_sheet = sheet_names[0]
            
            # Update view
            self._view.populate_sheet_selector(sheet_names)
            self._view.populate_data_table(dataframe)
            self._view.enable_controls(True)
            self._view.set_data_loaded_indicator(True)
            
            return True
            
        except DataLoadError as e:
            self._view.show_error("Load Error", str(e))
            return False
    
    def change_sheet(self, sheet_name: str) -> None:
        """
        Change the active data sheet.
        
        Args:
            sheet_name: Name of the sheet to activate
        """
        try:
            dataframe = self._data_loader.parse_sheet(sheet_name)
            self._experimental_data.dataframe = dataframe
            self._experimental_data.current_sheet = sheet_name
            self._view.populate_data_table(dataframe)
            
        except DataLoadError as e:
            self._view.show_error("Error", str(e))
    
    def perform_calculation(self, calc_type: CalculationType) -> bool:
        """
        Perform the selected calculation type.
        
        Args:
            calc_type: Type of calculation to perform
            
        Returns:
            True if calculation successful
        """
        if not self._experimental_data.is_loaded:
            self._view.show_error("Error", "Please load data first.")
            return False
        
        calculation_map = {
            CalculationType.ZFC: self._calculate_zfc,
            CalculationType.TC: self._calculate_tc,
            CalculationType.TIRR: self._calculate_tirr,
            CalculationType.TCO: self._calculate_tco,
            CalculationType.COHERENCE_LENGTH: self._calculate_coherence_length,
            CalculationType.DIMENSIONALITY: self._calculate_dimensionality,
        }
        
        calculator = calculation_map.get(calc_type)
        if calculator:
            return calculator()
        
        self._view.show_error("Error", "Unknown calculation type.")
        return False
    
    def _calculate_zfc(self) -> bool:
        """Calculate and plot ZFC magnetization curve."""
        inputs = self._view.get_input_values()
        
        # Validate inputs
        is_valid, error_msg = self._zfc_validator.validate(
            inputs.get('mass', ''),
            inputs.get('sample_name', ''),
            inputs.get('zfc_start', ''),
            inputs.get('zfc_end', '')
        )
        
        if not is_valid:
            self._view.show_error("Validation Error", error_msg)
            return False
        
        try:
            mass = float(inputs['mass'])
            start = int(inputs['zfc_start'])
            end = int(inputs['zfc_end'])
            
            # Calculate magnetization
            magnetization = self._experimental_data.calculate_magnetization(mass)
            temperature = self._experimental_data.get_temperature()
            
            # Extract data range
            x_data = temperature.iloc[start:end].values
            y_data = magnetization.iloc[start:end].values
            
            # Update sample
            self._current_sample.name = inputs['sample_name']
            self._current_sample.mass = mass
            self._current_sample.temperature_data = x_data
            self._current_sample.magnetization_data = y_data
            
            # Plot
            self._view.update_plot(
                x_data=[x_data],
                y_data=[y_data],
                labels=['', 'T (K)', 'M (emu/g)']
            )
            
            return True
            
        except Exception as e:
            self._view.show_error("Calculation Error", str(e))
            return False
    
    def _calculate_tc(self) -> bool:
        """Calculate critical temperature Tc."""
        inputs = self._view.get_input_values()
        
        # Validate all required inputs
        required_fields = ['mass', 'zfc_start', 'zfc_end', 
                          't_initial', 't_final', 'm_initial', 'm_final',
                          't_range_1_start', 't_range_1_end',
                          't_range_2_start', 't_range_2_end']
        
        for field in required_fields:
            if not inputs.get(field):
                self._view.show_error("Error", f"Field '{field}' is required.")
                return False
        
        try:
            mass = float(inputs['mass'])
            magnetization = self._experimental_data.calculate_magnetization(mass)
            temperature = self._experimental_data.get_temperature()
            
            range_1 = (int(inputs['t_range_1_start']), int(inputs['t_range_1_end']))
            range_2 = (int(inputs['t_range_2_start']), int(inputs['t_range_2_end']))
            t_range = (float(inputs['t_initial']), float(inputs['t_final']))
            m_range = (float(inputs['m_initial']), float(inputs['m_final']))
            
            tc, regression_1, regression_2 = self._temp_calculator.calculate_tc(
                temperature, magnetization, range_1, range_2, t_range, m_range
            )
            
            self._current_sample.tc = tc
            
            # Format result
            result_text = f"Tc = {tc:.3f} K"
            self._view.update_results(result_text)
            
            # Plot with regression lines
            start = int(inputs['zfc_start'])
            end = int(inputs['zfc_end'])
            
            self._view.update_plot(
                x_data=[
                    temperature.iloc[start:end].values,
                    regression_1.x_predicted,
                    regression_2.x_predicted
                ],
                y_data=[
                    magnetization.iloc[start:end].values,
                    regression_1.y_predicted,
                    regression_2.y_predicted
                ],
                labels=['', 'T (K)', 'M (emu/g)']
            )
            
            return True
            
        except Exception as e:
            self._view.show_error("Calculation Error", str(e))
            return False
    
    def _calculate_tirr(self) -> bool:
        """Calculate irreversibility temperature."""
        # Implementation would follow similar pattern
        pass
    
    def _calculate_tco(self) -> bool:
        """Calculate onset critical temperature."""
        # Implementation would follow similar pattern
        pass
    
    def _calculate_coherence_length(self) -> bool:
        """Calculate coherence lengths."""
        inputs = self._view.get_input_values()
        
        # Validate Tco is calculated
        if self._current_sample.tco == 0:
            self._view.show_error("Error", "Please calculate Tco first.")
            return False
        
        # Validate interplanar distance
        result = self._validator.validate_numeric(
            inputs.get('interplanar_distance', ''),
            "Interplanar Distance",
            allow_negative=False,
            min_value=0.0001
        )
        
        if not result.is_valid:
            self._view.show_error("Validation Error", result.error_message)
            return False
        
        try:
            s = result.value
            
            # Get prepared data (would come from previous Tco calculation)
            reduced_temp, delta_t_squared = self._coherence_calculator.prepare_data_for_fit(
                self._current_sample.temperature_data,
                np.zeros_like(self._current_sample.temperature_data),  # delta_t
                self._current_sample.tco
            )
            
            result = self._coherence_calculator.calculate_from_fluctuations(
                reduced_temp, delta_t_squared, s
            )
            
            # Update sample
            self._current_sample.asl = result.asl
            self._current_sample.bld = result.bld
            self._current_sample.coherence_length_ab = result.coherence_ab
            self._current_sample.coherence_length_c = result.coherence_c
            self._current_sample.gamma = result.gamma
            
            # Format results
            result_text = (
                f"Asl = {result.asl:.3E}\n"
                f"Bld = {result.bld:.3E}\n"
                f"ξab(0) = {result.coherence_ab:.3E} Å\n"
                f"ξc(0) = {result.coherence_c:.3E} Å\n"
                f"γ = {result.gamma:.3f}"
            )
            self._view.update_results(result_text)
            
            # Plot
            self._view.update_plot(
                x_data=[reduced_temp],
                y_data=[delta_t_squared],
                labels=['', '(T-Tco)/Tco', '(T/Δχ)²'],
                cursor=True
            )
            
            return True
            
        except Exception as e:
            self._view.show_error("Calculation Error", str(e))
            return False
    
    def _calculate_dimensionality(self) -> bool:
        """Calculate dimensionality parameter."""
        # Implementation would follow similar pattern
        pass
    
    def save_to_database(self) -> bool:
        """Save current sample results to database."""
        if not self._current_sample.name:
            self._view.show_error("Error", "No sample data to save.")
            return False
        
        try:
            sample_data = self._current_sample.to_dict()
            self._repository.save_sample(sample_data)
            self._view.show_info("Success", "Data saved successfully.")
            return True
            
        except Exception as e:
            self._view.show_error("Database Error", str(e))
            return False
    
    def send_to_report(self) -> dict:
        """Get current sample data for report generation."""
        return self._current_sample.to_dict()
    
    def get_current_sample(self) -> SuperconductorSample:
        """Get the current sample model."""
        return self._current_sample
