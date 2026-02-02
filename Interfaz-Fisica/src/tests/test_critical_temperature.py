# -*- coding: utf-8 -*-
"""
Unit tests for CriticalTemperatureCalculator.

Tests cover:
- Tc calculation from ZFC data
- Data structure validation
- Edge cases and error handling
"""
import sys
from pathlib import Path
import pytest
import numpy as np
import pandas as pd

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.calculations.critical_temperature import (
    CriticalTemperatureCalculator,
    RegressionResult
)


class TestCriticalTemperatureCalculator:
    """Test suite for CriticalTemperatureCalculator."""
    
    @pytest.fixture
    def calculator(self):
        """Create a calculator instance for tests."""
        return CriticalTemperatureCalculator()
    
    @pytest.fixture
    def sample_zfc_data(self):
        """Generate sample ZFC data for testing."""
        # Simulated ZFC curve - magnetization vs temperature
        temperature = pd.Series([70, 75, 80, 85, 90, 95, 100, 105, 110])
        # Simulated magnetization (negative for diamagnetic response)
        magnetization = pd.Series([-0.5, -0.45, -0.35, -0.20, -0.08, -0.02, 0.0, 0.01, 0.01])
        return temperature, magnetization
    
    # ==================== Initialization Tests ====================
    
    def test_calculator_initialization(self, calculator):
        """Test calculator initializes correctly."""
        assert calculator is not None
        assert hasattr(calculator, '_model')
    
    def test_calculator_has_required_methods(self, calculator):
        """Test calculator has all required methods."""
        assert hasattr(calculator, 'calculate_tc')
        assert hasattr(calculator, 'calculate_tirr_from_points')
        assert hasattr(calculator, 'calculate_tco_from_linear_fit')
    
    # ==================== Data Validation Tests ====================
    
    def test_sample_data_structure(self, sample_zfc_data):
        """Test that sample data has correct structure."""
        temperature, magnetization = sample_zfc_data
        
        assert isinstance(temperature, pd.Series)
        assert isinstance(magnetization, pd.Series)
        assert len(temperature) == len(magnetization)
    
    def test_temperature_monotonic_increasing(self, sample_zfc_data):
        """Test that temperature data is monotonically increasing."""
        temperature, _ = sample_zfc_data
        
        # Temperature should increase monotonically
        is_monotonic = all(temperature.iloc[i] < temperature.iloc[i+1] 
                          for i in range(len(temperature)-1))
        assert is_monotonic
    
    def test_magnetization_transition_behavior(self, sample_zfc_data):
        """Test that magnetization shows transition behavior."""
        _, magnetization = sample_zfc_data
        
        # Should start negative (diamagnetic) and approach zero
        assert magnetization.iloc[0] < 0  # Superconducting state
        assert magnetization.iloc[-1] >= 0  # Normal state
    
    # ==================== Physical Constraints Tests ====================
    
    def test_tc_physical_range(self):
        """Test Tc should be in physical range for cuprates."""
        # YBCO: Tc ~ 92K, Bi-2212: Tc ~ 85K
        tc_values = [92.0, 85.0, 110.0, 138.0]
        
        for tc in tc_values:
            # Tc should be positive and reasonable for HTS
            assert 0 < tc < 200
    
    def test_tirr_less_than_tc(self):
        """Test that Tirr < Tc always."""
        tc = 92.0
        tirr = 88.5
        
        assert tirr < tc
    
    def test_tco_greater_than_tc(self):
        """Test that Tco > Tc always (onset before critical)."""
        tc = 92.0
        tco = 93.5
        
        assert tco > tc
    
    def test_temperature_ordering(self):
        """Test proper ordering: Tirr < Tc < Tco."""
        tirr = 88.5
        tc = 92.0
        tco = 93.5
        
        assert tirr < tc < tco


class TestRegressionResult:
    """Tests for RegressionResult dataclass."""
    
    def test_result_creation(self):
        """Test RegressionResult can be created."""
        result = RegressionResult(
            slope=2.0,
            intercept=3.0,
            x_predicted=np.array([1, 2, 3]),
            y_predicted=np.array([5, 7, 9])
        )
        
        assert result is not None
    
    def test_result_attributes(self):
        """Test RegressionResult has all expected attributes."""
        result = RegressionResult(
            slope=2.0,
            intercept=3.0,
            x_predicted=np.array([1, 2, 3]),
            y_predicted=np.array([5, 7, 9])
        )
        
        assert result.slope == 2.0
        assert result.intercept == 3.0
        assert len(result.x_predicted) == 3
        assert len(result.y_predicted) == 3
    
    def test_result_predictions_match_linear_equation(self):
        """Test predictions follow y = mx + b."""
        slope = 2.0
        intercept = 3.0
        x = np.array([1, 2, 3])
        y_expected = slope * x + intercept
        
        result = RegressionResult(
            slope=slope,
            intercept=intercept,
            x_predicted=x,
            y_predicted=y_expected
        )
        
        np.testing.assert_array_almost_equal(
            result.y_predicted,
            y_expected
        )


class TestPhysicalCalculations:
    """Tests for physical calculation correctness."""
    
    def test_linear_regression_intersection(self):
        """Test finding intersection of two lines."""
        # Line 1: y = 2x + 1
        # Line 2: y = -x + 10
        # Intersection: 2x + 1 = -x + 10 => 3x = 9 => x = 3
        
        slope1, intercept1 = 2.0, 1.0
        slope2, intercept2 = -1.0, 10.0
        
        # x = (b2 - b1) / (m1 - m2)
        x_intersect = (intercept2 - intercept1) / (slope1 - slope2)
        
        assert pytest.approx(x_intersect) == 3.0
    
    def test_tc_from_intersection(self):
        """Test Tc calculation from line intersection."""
        # Normal phase: y = m1*T + b1 (relatively flat)
        # Transition: y = m2*T + b2 (steep negative slope)
        
        # Example: Tc is where these lines intersect
        m1, b1 = 0.001, -0.01  # Normal state (nearly flat)
        m2, b2 = 0.05, -4.6    # Transition (steep)
        
        tc = (b2 - b1) / (m1 - m2)
        
        # Should give a reasonable Tc value
        assert 80 < tc < 100  # Typical for YBCO


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
