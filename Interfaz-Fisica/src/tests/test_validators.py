# -*- coding: utf-8 -*-
"""
Unit tests for Validators.

Tests cover:
- Input validation
- Range validation
- Numeric validation
- Error messages
"""
import sys
from pathlib import Path
import pytest
import numpy as np

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.validators import (
    InputValidator,
    ZFCInputValidator,
    RangeValidator,
    NumericValidator,
    ValidationResult
)


class TestInputValidator:
    """Test suite for InputValidator."""
    
    def test_validate_numeric_valid(self):
        """Test validation passes with valid numeric value."""
        result = InputValidator.validate_numeric("123.45", "field")
        assert result.is_valid is True
        assert result.value == 123.45
    
    def test_validate_numeric_empty_string(self):
        """Test validation fails with empty string."""
        result = InputValidator.validate_numeric("", "field")
        assert result.is_valid is False
    
    def test_validate_numeric_invalid_string(self):
        """Test validation fails with non-numeric string."""
        result = InputValidator.validate_numeric("abc", "field")
        assert result.is_valid is False
    
    def test_validate_non_empty_with_value(self):
        """Test validation passes with non-empty value."""
        result = InputValidator.validate_non_empty("test", "field")
        assert result.is_valid is True
    
    def test_validate_non_empty_with_empty_string(self):
        """Test validation fails with empty string."""
        result = InputValidator.validate_non_empty("", "field")
        assert result.is_valid is False
    
    def test_validate_non_empty_with_whitespace(self):
        """Test validation fails with whitespace only."""
        result = InputValidator.validate_non_empty("   ", "field")
        assert result.is_valid is False


class TestZFCInputValidator:
    """Test suite for ZFCInputValidator."""
    
    @pytest.fixture
    def validator(self):
        """Create validator instance."""
        return ZFCInputValidator()
    
    def test_validate_all_inputs_valid(self, validator):
        """Test validation with all valid inputs."""
        is_valid, error = validator.validate(
            mass="0.5",
            sample_name="YBCO-001",
            start_index="10",
            end_index="50"
        )
        assert is_valid is True
        assert error == ""
    
    def test_validate_invalid_mass(self, validator):
        """Test validation fails with invalid mass."""
        is_valid, error = validator.validate(
            mass="invalid",
            sample_name="YBCO-001",
            start_index="10",
            end_index="50"
        )
        assert is_valid is False
        assert "Mass" in error
    
    def test_validate_empty_sample_name(self, validator):
        """Test validation fails with empty sample name."""
        is_valid, error = validator.validate(
            mass="0.5",
            sample_name="",
            start_index="10",
            end_index="50"
        )
        assert is_valid is False
        assert "Sample Name" in error
    
    def test_validate_invalid_range(self, validator):
        """Test validation fails with invalid range (start >= end)."""
        is_valid, error = validator.validate(
            mass="0.5",
            sample_name="YBCO-001",
            start_index="50",
            end_index="10"
        )
        assert is_valid is False


class TestRangeValidator:
    """Test suite for RangeValidator."""
    
    def test_validate_in_range_valid(self):
        """Test value within range."""
        result = RangeValidator.validate(5.0, 0.0, 10.0, "value")
        assert result is True
    
    def test_validate_at_lower_bound(self):
        """Test value at lower bound."""
        result = RangeValidator.validate(0.0, 0.0, 10.0, "value")
        assert result is True
    
    def test_validate_at_upper_bound(self):
        """Test value at upper bound."""
        result = RangeValidator.validate(10.0, 0.0, 10.0, "value")
        assert result is True
    
    def test_validate_below_range(self):
        """Test value below range."""
        with pytest.raises(ValueError):
            RangeValidator.validate(-1.0, 0.0, 10.0, "value")
    
    def test_validate_above_range(self):
        """Test value above range."""
        with pytest.raises(ValueError):
            RangeValidator.validate(11.0, 0.0, 10.0, "value")
    
    def test_validate_temperature_range(self):
        """Test typical temperature range for superconductors."""
        result = RangeValidator.validate(92.0, 0.0, 300.0, "temperature")
        assert result is True
    
    def test_validate_field_range(self):
        """Test typical magnetic field range."""
        result = RangeValidator.validate(10000, 0, 100000, "field")
        assert result is True


class TestNumericValidator:
    """Test suite for NumericValidator."""
    
    def test_validate_positive_with_positive(self):
        """Test positive validation with positive number."""
        result = NumericValidator.validate_positive(5.0, "value")
        assert result is True
    
    def test_validate_positive_with_zero(self):
        """Test positive validation with zero."""
        with pytest.raises(ValueError):
            NumericValidator.validate_positive(0.0, "value")
    
    def test_validate_positive_with_negative(self):
        """Test positive validation with negative number."""
        with pytest.raises(ValueError):
            NumericValidator.validate_positive(-5.0, "value")
    
    def test_validate_non_negative_with_positive(self):
        """Test non-negative validation with positive number."""
        result = NumericValidator.validate_non_negative(5.0, "value")
        assert result is True
    
    def test_validate_non_negative_with_zero(self):
        """Test non-negative validation with zero."""
        result = NumericValidator.validate_non_negative(0.0, "value")
        assert result is True
    
    def test_validate_non_negative_with_negative(self):
        """Test non-negative validation with negative number."""
        with pytest.raises(ValueError):
            NumericValidator.validate_non_negative(-5.0, "value")
    
    def test_validate_is_finite_with_normal_number(self):
        """Test finite validation with normal number."""
        result = NumericValidator.validate_finite(5.0, "value")
        assert result is True
    
    def test_validate_is_finite_with_inf(self):
        """Test finite validation with infinity."""
        with pytest.raises(ValueError):
            NumericValidator.validate_finite(float('inf'), "value")
    
    def test_validate_is_finite_with_nan(self):
        """Test finite validation with NaN."""
        with pytest.raises(ValueError):
            NumericValidator.validate_finite(float('nan'), "value")


class TestPhysicalParameterValidation:
    """Tests for validating physical parameters."""
    
    def test_critical_temperature_range(self):
        """Test Tc is in valid range for known superconductors."""
        tc_values = [4.2, 9.2, 23.0, 39.0, 92.0, 110.0, 138.0]
        
        for tc in tc_values:
            result = RangeValidator.validate(tc, 0.0, 300.0, "Tc")
            assert result is True
    
    def test_coherence_length_range(self):
        """Test coherence length is in valid range."""
        xi_values = [3.0, 15.0, 50.0, 100.0, 500.0]
        
        for xi in xi_values:
            result = RangeValidator.validate(xi, 0.1, 10000.0, "coherence_length")
            assert result is True
    
    def test_anisotropy_ratio_range(self):
        """Test anisotropy ratio is in valid range."""
        gamma_values = [1.0, 5.0, 7.0, 50.0, 150.0, 200.0]
        
        for gamma in gamma_values:
            result = RangeValidator.validate(gamma, 1.0, 1000.0, "gamma")
            assert result is True
    
    def test_dimensionality_parameter_range(self):
        """Test dimensionality parameter χ is in valid range."""
        chi_values = [0.3, 0.5, 0.65, 0.8, 0.95]
        
        for chi in chi_values:
            result = RangeValidator.validate(chi, 0.0, 1.0, "dimensionality")
            assert result is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
