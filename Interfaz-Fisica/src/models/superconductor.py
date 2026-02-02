# -*- coding: utf-8 -*-
"""
Superconductor Model - Domain entity representing superconductor data and properties.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import numpy as np
import pandas as pd


@dataclass
class SuperconductorSample:
    """Domain model representing a superconductor sample with its properties."""
    
    # Sample identification
    name: str = ""
    date: datetime = field(default_factory=datetime.now)
    
    # Experimental data
    mass: float = 0.0
    magnetic_field: float = 0.0
    interplanar_distance: float = 0.0
    
    # Critical temperatures (K)
    tc: float = 0.0          # Critical temperature
    tirr: float = 0.0        # Irreversibility temperature
    tco: float = 0.0         # Onset critical temperature
    
    # Physical parameters
    asl: float = 0.0         # Slope parameter
    bld: float = 0.0         # Layer decoupling parameter
    coherence_length_ab: float = 0.0  # ξab(0)
    coherence_length_c: float = 0.0   # ξc(0)
    gamma: float = 0.0       # Anisotropy parameter
    dimensionality: float = 0.0
    
    # Raw data
    temperature_data: np.ndarray = field(default_factory=lambda: np.array([]))
    magnetization_data: np.ndarray = field(default_factory=lambda: np.array([]))
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database storage."""
        return {
            'sample_name': self.name,
            'tc': self.tc,
            'tirr': self.tirr,
            'tco': self.tco,
            'dimensionality': self.dimensionality,
            'asl': self.asl,
            'bld': self.bld,
            'coherence_ab': self.coherence_length_ab,
            'coherence_c': self.coherence_length_c,
            'gamma': self.gamma,
            'date': self.date.strftime('%Y-%m-%d')
        }


@dataclass
class ExperimentalData:
    """Container for experimental measurement data."""
    
    dataframe: pd.DataFrame = field(default_factory=pd.DataFrame)
    sheet_names: list[str] = field(default_factory=list)
    current_sheet: str = ""
    
    # Data ranges
    zfc_start: int = 0
    zfc_end: int = 0
    fc_start: int = 0
    fc_end: int = 0
    
    # Regression parameters
    t_initial_1: int = 0
    t_end_1: int = 0
    t_initial_2: int = 0
    t_end_2: int = 0
    
    @property
    def is_loaded(self) -> bool:
        """Check if data has been loaded."""
        return not self.dataframe.empty
    
    def get_temperature(self) -> pd.Series:
        """Get temperature column."""
        return self.dataframe.get('Temperature (K)', pd.Series())
    
    def get_moment(self) -> pd.Series:
        """Get magnetic moment column."""
        return self.dataframe.get('Moment (emu)', pd.Series())
    
    def get_magnetic_field(self) -> pd.Series:
        """Get magnetic field column."""
        return self.dataframe.get('Magnetic Field (Oe)', pd.Series())
    
    def calculate_magnetization(self, mass: float) -> pd.Series:
        """Calculate magnetization from moment and mass."""
        moment = self.get_moment()
        if moment.empty or mass <= 0:
            return pd.Series()
        return moment / mass
    
    def calculate_susceptibility(self, magnetization: pd.Series) -> pd.Series:
        """Calculate magnetic susceptibility."""
        field = self.get_magnetic_field()
        if field.empty:
            return pd.Series()
        return magnetization / field
