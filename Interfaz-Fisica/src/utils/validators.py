# -*- coding: utf-8 -*-
"""
Validators - Input validation utilities.
Centralizes all validation logic for reusability and consistency.
"""
from typing import Tuple, Optional, Any
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Result of a validation operation."""
    is_valid: bool
    error_message: str = ""
    value: Any = None


class InputValidator:
    """
    Validator for user inputs.
    
    Centralizes validation logic to avoid code duplication
    and ensure consistent error handling.
    """
    
    @staticmethod
    def validate_numeric(
        value: str,
        field_name: str,
        allow_negative: bool = True,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None
    ) -> ValidationResult:
        """
        Validate that a string represents a valid number.
        
        Args:
            value: String value to validate
            field_name: Name of the field for error messages
            allow_negative: Whether negative values are allowed
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Returns:
            ValidationResult with parsed value if valid
        """
        if not value or not value.strip():
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} is required."
            )
        
        try:
            numeric_value = float(value.strip())
        except ValueError:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be a valid number."
            )
        
        if not allow_negative and numeric_value < 0:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} cannot be negative."
            )
        
        if min_value is not None and numeric_value < min_value:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be at least {min_value}."
            )
        
        if max_value is not None and numeric_value > max_value:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be at most {max_value}."
            )
        
        return ValidationResult(is_valid=True, value=numeric_value)
    
    @staticmethod
    def validate_integer(
        value: str,
        field_name: str,
        allow_negative: bool = False,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None
    ) -> ValidationResult:
        """
        Validate that a string represents a valid integer.
        
        Args:
            value: String value to validate
            field_name: Name of the field for error messages
            allow_negative: Whether negative values are allowed
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Returns:
            ValidationResult with parsed value if valid
        """
        if not value or not value.strip():
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} is required."
            )
        
        try:
            int_value = int(value.strip())
        except ValueError:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be a valid integer."
            )
        
        if not allow_negative and int_value < 0:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} cannot be negative."
            )
        
        if min_value is not None and int_value < min_value:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be at least {min_value}."
            )
        
        if max_value is not None and int_value > max_value:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} must be at most {max_value}."
            )
        
        return ValidationResult(is_valid=True, value=int_value)
    
    @staticmethod
    def validate_non_empty(value: str, field_name: str) -> ValidationResult:
        """
        Validate that a string is not empty.
        
        Args:
            value: String value to validate
            field_name: Name of the field for error messages
            
        Returns:
            ValidationResult
        """
        if not value or not value.strip():
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name} is required."
            )
        
        return ValidationResult(is_valid=True, value=value.strip())
    
    @staticmethod
    def validate_range(
        start: int,
        end: int,
        field_name: str = "Range"
    ) -> ValidationResult:
        """
        Validate that a range is valid (start < end).
        
        Args:
            start: Start value
            end: End value
            field_name: Name for error messages
            
        Returns:
            ValidationResult
        """
        if start >= end:
            return ValidationResult(
                is_valid=False,
                error_message=f"{field_name}: start must be less than end."
            )
        
        return ValidationResult(is_valid=True, value=(start, end))


class ZFCInputValidator:
    """Validator specifically for ZFC calculation inputs."""
    
    def __init__(self):
        self._validator = InputValidator()
    
    def validate(
        self,
        mass: str,
        sample_name: str,
        start_index: str,
        end_index: str
    ) -> Tuple[bool, str]:
        """
        Validate all inputs for ZFC calculation.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate mass
        result = self._validator.validate_numeric(
            mass, "Mass", allow_negative=False, min_value=0.0001
        )
        if not result.is_valid:
            return False, result.error_message
        
        # Validate sample name
        result = self._validator.validate_non_empty(sample_name, "Sample Name")
        if not result.is_valid:
            return False, result.error_message
        
        # Validate indices
        result = self._validator.validate_integer(start_index, "Start Index")
        if not result.is_valid:
            return False, result.error_message
        start_val = result.value
        
        result = self._validator.validate_integer(end_index, "End Index")
        if not result.is_valid:
            return False, result.error_message
        end_val = result.value
        
        # Validate range
        result = self._validator.validate_range(start_val, end_val, "Data Range")
        if not result.is_valid:
            return False, result.error_message
        
        return True, ""


class RangeValidator:
    """Validator for numeric ranges."""
    
    @staticmethod
    def validate(
        value: float,
        min_value: float,
        max_value: float,
        field_name: str = "Value"
    ) -> bool:
        """
        Validate that a value is within a specified range.
        
        Args:
            value: Value to validate
            min_value: Minimum allowed value (inclusive)
            max_value: Maximum allowed value (inclusive)
            field_name: Name for error messages
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If value is out of range
        """
        if value < min_value or value > max_value:
            raise ValueError(
                f"{field_name} must be between {min_value} and {max_value}, got {value}"
            )
        return True


class NumericValidator:
    """Validator for numeric values."""
    
    @staticmethod
    def validate_positive(value: float, field_name: str = "Value") -> bool:
        """
        Validate that a value is strictly positive.
        
        Args:
            value: Value to validate
            field_name: Name for error messages
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If value is not positive
        """
        if value <= 0:
            raise ValueError(f"{field_name} must be positive, got {value}")
        return True
    
    @staticmethod
    def validate_non_negative(value: float, field_name: str = "Value") -> bool:
        """
        Validate that a value is non-negative (>= 0).
        
        Args:
            value: Value to validate
            field_name: Name for error messages
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If value is negative
        """
        if value < 0:
            raise ValueError(f"{field_name} cannot be negative, got {value}")
        return True
    
    @staticmethod
    def validate_finite(value: float, field_name: str = "Value") -> bool:
        """
        Validate that a value is finite (not inf or nan).
        
        Args:
            value: Value to validate
            field_name: Name for error messages
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If value is not finite
        """
        import math
        if math.isinf(value) or math.isnan(value):
            raise ValueError(f"{field_name} must be finite, got {value}")
        return True
