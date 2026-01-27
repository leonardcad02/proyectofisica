# -*- coding: utf-8 -*-
"""
Critical Temperature Calculations - Service for calculating Tc, Tirr, Tco.
Follows Single Responsibility Principle - only handles temperature calculations.
"""
import math
from dataclasses import dataclass
from typing import Tuple, Optional

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


@dataclass
class RegressionResult:
    """Result container for linear regression calculations."""
    slope: float
    intercept: float
    x_predicted: np.ndarray
    y_predicted: np.ndarray


class CriticalTemperatureCalculator:
    """
    Calculator for critical temperature parameters in superconductors.
    
    This class encapsulates all the physics calculations related to
    critical temperatures (Tc, Tirr, Tco) in high-temperature superconductors.
    """
    
    def __init__(self):
        self._model = LinearRegression()
    
    def calculate_tc(
        self,
        temperature: pd.Series,
        magnetization: pd.Series,
        range_1: Tuple[int, int],
        range_2: Tuple[int, int],
        t_range: Tuple[float, float],
        m_range: Tuple[float, float]
    ) -> Tuple[float, RegressionResult, RegressionResult]:
        """
        Calculate critical temperature (Tc) using linear regression intersection.
        
        Args:
            temperature: Temperature data series
            magnetization: Magnetization data series
            range_1: Index range for first linear region (normal phase)
            range_2: Index range for second linear region (superconducting transition)
            t_range: Temperature range for prediction
            m_range: Magnetization range for prediction
            
        Returns:
            Tuple containing:
                - Tc value
                - Regression result for normal phase
                - Regression result for superconducting phase
        """
        # Prepare data for normal phase regression
        x_1 = temperature.iloc[range_1[0]:range_1[1]].values.reshape(-1, 1)
        y_1 = magnetization.iloc[range_1[0]:range_1[1]].values.reshape(-1, 1)
        
        # Prepare data for superconducting phase regression
        x_2 = temperature.iloc[range_2[0]:range_2[1]].values.reshape(-1, 1)
        y_2 = magnetization.iloc[range_2[0]:range_2[1]].values.reshape(-1, 1)
        
        # Fit models
        model_1 = LinearRegression()
        model_2 = LinearRegression()
        
        model_1.fit(x_1, y_1)
        model_2.fit(x_2, y_2)
        
        # Get parameters
        slope_1 = model_1.coef_[0][0]
        intercept_1 = model_1.intercept_[0]
        slope_2 = model_2.coef_[0][0]
        intercept_2 = model_2.intercept_[0]
        
        # Calculate intersection (Tc)
        tc = (intercept_2 - intercept_1) / (slope_1 - slope_2)
        
        # Generate predictions for plotting
        x_pred_1 = np.linspace(t_range[0], t_range[1], 100).reshape(-1, 1)
        y_pred_1 = model_1.predict(x_pred_1)
        
        x_pred_2 = np.linspace(m_range[0], m_range[1], 100).reshape(-1, 1)
        y_pred_2 = model_2.predict(x_pred_2)
        
        result_1 = RegressionResult(
            slope=slope_1,
            intercept=intercept_1,
            x_predicted=x_pred_1.flatten(),
            y_predicted=y_pred_1.flatten()
        )
        
        result_2 = RegressionResult(
            slope=slope_2,
            intercept=intercept_2,
            x_predicted=x_pred_2.flatten(),
            y_predicted=y_pred_2.flatten()
        )
        
        return tc, result_1, result_2
    
    def calculate_tirr_from_points(
        self,
        point_x: float,
        point_y: float
    ) -> float:
        """
        Calculate irreversibility temperature from cursor selection.
        
        Args:
            point_x: X coordinate from user selection
            point_y: Y coordinate from user selection
            
        Returns:
            Tirr value (temperature)
        """
        return point_x
    
    def calculate_tco_from_linear_fit(
        self,
        point_1: Tuple[float, float],
        point_2: Tuple[float, float]
    ) -> Tuple[float, float, float]:
        """
        Calculate onset critical temperature (Tco) from linear extrapolation.
        
        Uses two points selected by user to fit a line and find x-intercept.
        
        Args:
            point_1: First point (x, y)
            point_2: Second point (x, y)
            
        Returns:
            Tuple containing:
                - Tco value (x-intercept)
                - slope
                - y-intercept
        """
        x1, y1 = point_1
        x2, y2 = point_2
        
        slope = (y1 - y2) / (x1 - x2)
        y_intercept = y2 - slope * x2
        tco = -y_intercept / slope
        
        return tco, slope, y_intercept
    
    def calculate_reduced_temperature(
        self,
        temperature: pd.Series,
        tco: float
    ) -> pd.Series:
        """
        Calculate reduced temperature: t = (T - Tco) / Tco
        
        Args:
            temperature: Temperature data
            tco: Onset critical temperature
            
        Returns:
            Series of reduced temperatures
        """
        return (temperature - tco) / tco
    
    def calculate_delta_susceptibility(
        self,
        susceptibility: pd.Series,
        normal_susceptibility: pd.Series,
        temperature: pd.Series
    ) -> pd.Series:
        """
        Calculate delta susceptibility for Tco analysis.
        
        Args:
            susceptibility: Measured susceptibility
            normal_susceptibility: Normal state susceptibility
            temperature: Temperature data
            
        Returns:
            -T/Δχ values
        """
        delta_chi = susceptibility - (1 / normal_susceptibility)
        return -1 * (temperature / delta_chi)
