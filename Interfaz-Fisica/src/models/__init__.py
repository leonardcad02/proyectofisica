# -*- coding: utf-8 -*-
"""
Models package - Domain entities and calculation logic.

This package contains:
- Domain models (SuperconductorSample, ExperimentalData)
- Calculation classes for critical parameters
"""

from .superconductor import SuperconductorSample, ExperimentalData
from .calculations import (
    CriticalTemperatureCalculator,
    CoherenceLengthCalculator,
)

__all__ = [
    'SuperconductorSample',
    'ExperimentalData',
    'CriticalTemperatureCalculator',
    'CoherenceLengthCalculator',
]
