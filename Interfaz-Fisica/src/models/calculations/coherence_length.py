# -*- coding: utf-8 -*-
"""
Coherence Length Calculator - Service for calculating superconductor coherence lengths.
"""
import math
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import Tuple

import numpy as np
from numpy import poly1d, polyfit
from sklearn.metrics import r2_score

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.constants import PHYSICAL_CONSTANTS


@dataclass
class CoherenceLengthResult:
    """Result container for coherence length calculations."""
    asl: float                    # Slope parameter (1/K)
    bld: float                    # Layer decoupling parameter
    coherence_ab: float           # ξab(0) in Angstroms
    coherence_c: float            # ξc(0) in Angstroms
    gamma: float                  # Anisotropy ratio
    r_squared: float              # Fit quality
    polynomial_coefficients: Tuple[float, float, float]


class CoherenceLengthCalculator:
    """
    Calculator for coherence length in layered superconductors.
    
    Implements the magnetic fluctuation model to extract:
    - ξab(0): In-plane coherence length
    - ξc(0): Out-of-plane coherence length
    - γ: Anisotropy parameter
    """
    
    def __init__(self):
        self._constants = PHYSICAL_CONSTANTS
    
    def calculate_from_fluctuations(
        self,
        reduced_temperature: np.ndarray,
        delta_t_squared: np.ndarray,
        interplanar_distance: float
    ) -> CoherenceLengthResult:
        """
        Calculate coherence lengths from magnetic fluctuation data.
        
        Uses polynomial fit to (T/Δχ)² vs reduced temperature to extract
        the Asl and Bld parameters, then calculates coherence lengths.
        
        Args:
            reduced_temperature: (T - Tco)/Tco values
            delta_t_squared: (T/Δχ)² values
            interplanar_distance: s parameter in Angstroms
            
        Returns:
            CoherenceLengthResult with all calculated parameters
        """
        # Fit second-order polynomial
        x = reduced_temperature
        y = delta_t_squared
        
        coefficients = polyfit(x, y, 2)
        model = poly1d(coefficients)
        
        r_squared = r2_score(y, model(x))
        
        a = coefficients[0]  # Coefficient of x²
        b = coefficients[1]  # Coefficient of x
        
        # Calculate Asl and Bld
        asl = 1.0 / math.sqrt(4 * abs(a))
        bld = b * (asl ** 2)
        
        asl = abs(asl)
        bld = abs(bld)
        
        # Calculate coherence lengths using physical constants
        phi0 = self._constants.FLUX_QUANTUM
        mu0 = self._constants.VACUUM_PERMEABILITY
        kb = self._constants.BOLTZMANN_CONSTANT
        s = interplanar_distance
        
        # ξab(0) calculation
        coherence_ab = math.sqrt(
            (3 * asl * (phi0 ** 2) * s) / 
            (mu0 * kb * math.pi)
        )
        
        # ξc(0) calculation
        coherence_c = math.sqrt(s * bld) / 2
        
        # Anisotropy ratio
        gamma = coherence_ab / coherence_c if coherence_c > 0 else 0
        
        return CoherenceLengthResult(
            asl=asl,
            bld=bld,
            coherence_ab=coherence_ab,
            coherence_c=coherence_c,
            gamma=gamma,
            r_squared=r_squared,
            polynomial_coefficients=(coefficients[0], coefficients[1], coefficients[2])
        )
    
    def prepare_data_for_fit(
        self,
        temperature: np.ndarray,
        delta_t: np.ndarray,
        tco: float,
        start_index: int = 2,
        end_index: int = 260
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare data for coherence length fitting.
        
        Args:
            temperature: Raw temperature data
            delta_t: Delta T values
            tco: Onset critical temperature
            start_index: Start index for data range
            end_index: End index for data range
            
        Returns:
            Tuple of (reduced_temperature, delta_t_squared) arrays
        """
        # Calculate reduced temperature
        reduced_temp = (temperature - tco) / tco
        
        # Calculate (delta_t)²
        delta_t_squared = delta_t ** 2
        
        # Apply range limits
        reduced_temp = reduced_temp[start_index:end_index]
        delta_t_squared = delta_t_squared[start_index:end_index]
        
        return reduced_temp, delta_t_squared
