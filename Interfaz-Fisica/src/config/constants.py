# -*- coding: utf-8 -*-
"""
Physical constants and application configuration.
All physical constants used in superconductor calculations.
"""
from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class PhysicalConstants:
    """Physical constants for superconductor calculations."""
    
    # Magnetic flux quantum (Wb)
    FLUX_QUANTUM: Final[float] = 2.067833636e-15
    
    # Vacuum permeability (H/m)
    VACUUM_PERMEABILITY: Final[float] = 1.256637061e-6
    
    # Boltzmann constant (J/K)
    BOLTZMANN_CONSTANT: Final[float] = 1.380648e-23


@dataclass(frozen=True)
class AppConfig:
    """Application configuration."""
    
    APP_TITLE: str = "DETERMINATION OF CRITICAL PARAMETERS FROM STUDY OF MAGNETIC FLUCTUATIONS IN HTCS"
    VERSION: str = "1.0.0"
    
    # Window sizes
    MAIN_WINDOW_SIZE: tuple[int, int] = (713, 469)
    ANALYSIS_WINDOW_SIZE: tuple[int, int] = (1200, 750)
    
    # File paths
    ICON_PATH: str = "../Img/Telematica.png"
    DATABASE_PATH: str = "../Database/cupratos.db"
    CSV_OUTPUT_PATH: str = "../Archivos_csv/"
    

# Singleton instances
PHYSICAL_CONSTANTS = PhysicalConstants()
APP_CONFIG = AppConfig()
