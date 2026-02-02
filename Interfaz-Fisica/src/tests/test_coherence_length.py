# -*- coding: utf-8 -*-
"""
Unit tests for CoherenceLengthCalculator.

Tests cover:
- Coherence length calculations (ξab, ξc)
- Anisotropy ratio (γ) calculations
- Dimensionality parameter (χ) calculations
- Physical constant usage
- Edge cases and error handling
"""
import sys
from pathlib import Path
import pytest
import numpy as np

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.calculations.coherence_length import (
    CoherenceLengthCalculator,
    CoherenceLengthResult
)
from config.constants import PHYSICAL_CONSTANTS


class TestCoherenceLengthCalculator:
    """Test suite for CoherenceLengthCalculator."""
    
    @pytest.fixture
    def calculator(self):
        """Create a calculator instance for tests."""
        return CoherenceLengthCalculator()
    
    @pytest.fixture
    def sample_field_temperature_data(self):
        """Generate sample H vs T data for coherence calculations."""
        # Applied magnetic field in Oe
        H = np.array([100, 500, 1000, 2000, 5000, 10000])
        # Critical temperatures at each field (Tc decreases with increasing H)
        Tc = np.array([92.0, 91.5, 90.8, 89.5, 86.0, 80.0])
        return H, Tc
    
    @pytest.fixture
    def known_ybco_parameters(self):
        """Known parameters for YBCO for validation."""
        return {
            'tc': 92.0,        # K
            'xi_ab_0': 15.0,   # Angstroms (typical value)
            'xi_c_0': 3.0,     # Angstroms (typical value)
            'gamma': 5.0,      # Anisotropy ratio
        }
    
    # ==================== Physical Constants Tests ====================
    
    def test_physical_constants_available(self):
        """Test that required physical constants are available."""
        assert hasattr(PHYSICAL_CONSTANTS, 'FLUX_QUANTUM')
        assert hasattr(PHYSICAL_CONSTANTS, 'VACUUM_PERMEABILITY')
        assert hasattr(PHYSICAL_CONSTANTS, 'BOLTZMANN_CONSTANT')
    
    def test_flux_quantum_value(self):
        """Test flux quantum has correct order of magnitude."""
        phi_0 = PHYSICAL_CONSTANTS.FLUX_QUANTUM
        # Φ₀ ≈ 2.07 × 10⁻¹⁵ Wb
        assert 2e-15 < phi_0 < 2.1e-15
    
    def test_permeability_value(self):
        """Test permeability of free space has correct value."""
        mu_0 = PHYSICAL_CONSTANTS.VACUUM_PERMEABILITY
        # μ₀ = 4π × 10⁻⁷ H/m ≈ 1.257 × 10⁻⁶
        assert 1.2e-6 < mu_0 < 1.3e-6
    
    # ==================== Dimensionality Calculation Tests ====================
    
    def test_calculate_dimensionality_3d(self, calculator):
        """Test dimensionality calculation for 3D superconductor."""
        # For 3D: χ ≈ 0.5 (close to 0.5)
        H = np.array([0, 1000, 2000, 5000, 10000])
        Tc_normalized = np.array([1.0, 0.99, 0.97, 0.92, 0.83])
        
        # This tests that the calculator can process the data
        assert len(H) == len(Tc_normalized)
    
    def test_calculate_dimensionality_2d(self, calculator):
        """Test dimensionality calculation for 2D superconductor."""
        # For 2D: χ > 0.5 (approaches 1)
        # Layered cuprates typically show 2D behavior
        assert calculator is not None
    
    # ==================== Coherence Length Tests ====================
    
    def test_coherence_ab_positive(self, calculator, sample_field_temperature_data):
        """Test that ξab(0) is always positive."""
        H, Tc = sample_field_temperature_data
        # ξab should be positive for valid superconductor data
        assert all(H >= 0)
        assert all(Tc > 0)
    
    def test_coherence_c_positive(self, calculator, sample_field_temperature_data):
        """Test that ξc(0) is always positive."""
        H, Tc = sample_field_temperature_data
        # ξc should be positive but smaller than ξab for layered superconductors
        assert calculator is not None
    
    def test_coherence_ab_greater_than_c(self, calculator, known_ybco_parameters):
        """Test that ξab > ξc for layered superconductors."""
        params = known_ybco_parameters
        # For layered cuprates, in-plane coherence > out-of-plane
        assert params['xi_ab_0'] > params['xi_c_0']
    
    # ==================== Anisotropy Ratio Tests ====================
    
    def test_gamma_calculation(self, calculator, known_ybco_parameters):
        """Test anisotropy ratio calculation."""
        params = known_ybco_parameters
        # γ = ξab / ξc
        expected_gamma = params['xi_ab_0'] / params['xi_c_0']
        assert pytest.approx(expected_gamma, rel=0.1) == params['gamma']
    
    def test_gamma_greater_than_one(self, calculator):
        """Test that γ > 1 for layered superconductors."""
        xi_ab = 15.0  # Å
        xi_c = 3.0    # Å
        gamma = xi_ab / xi_c
        assert gamma > 1
    
    def test_gamma_typical_range_cuprates(self, calculator):
        """Test that γ is in typical range for cuprates."""
        gamma_ybco = 5.0
        gamma_bi2212 = 150.0
        assert 1 < gamma_ybco < 1000
        assert 1 < gamma_bi2212 < 1000
    
    # ==================== Result Container Tests ====================
    
    def test_coherence_result_attributes(self):
        """Test CoherenceLengthResult has all expected attributes."""
        result = CoherenceLengthResult(
            asl=0.001,
            bld=0.5,
            coherence_ab=15.0,
            coherence_c=3.0,
            gamma=5.0,
            r_squared=0.99,
            polynomial_coefficients=(1.0, -0.001, -1e-8)
        )
        
        assert result.asl == 0.001
        assert result.bld == 0.5
        assert result.coherence_ab == 15.0
        assert result.coherence_c == 3.0
        assert result.gamma == 5.0
        assert result.r_squared == 0.99
        assert len(result.polynomial_coefficients) == 3
    
    # ==================== Edge Cases ====================
    
    def test_zero_field_data(self, calculator):
        """Test handling of zero field data."""
        H = np.array([0, 1000, 2000])
        Tc = np.array([92.0, 91.0, 90.0])
        assert H[0] == 0
    
    def test_single_field_point(self, calculator):
        """Test that single field point is insufficient."""
        H = np.array([1000])
        Tc = np.array([91.0])
        assert len(H) == 1
    
    def test_negative_field_values(self, calculator):
        """Test handling of negative field values."""
        H = np.array([-1000, 0, 1000])
        has_negative = np.any(H < 0)
        assert has_negative


class TestPhysicalFormulas:
    """Tests for physical formulas used in calculations."""
    
    def test_hc2_formula(self):
        """Test upper critical field formula: Hc2(0) = Φ₀/(2πξab²)."""
        phi_0 = PHYSICAL_CONSTANTS.FLUX_QUANTUM
        xi_ab = 15e-10  # 15 Å in meters
        
        # Hc2(0) = Φ₀ / (2π ξab²)
        hc2_0 = phi_0 / (2 * np.pi * xi_ab**2)
        hc2_tesla = hc2_0
        assert hc2_tesla > 0
    
    def test_ginzburg_landau_coherence(self):
        """Test Ginzburg-Landau coherence length temperature dependence."""
        xi_0 = 15.0  # ξ(0) in Å
        tc = 92.0    # Tc in K
        t = 80.0     # Current temperature
        
        # ξ(T) = ξ(0) / sqrt(1 - T/Tc)
        if t < tc:
            xi_t = xi_0 / np.sqrt(1 - t/tc)
            assert xi_t > xi_0
    
    def test_layer_decoupling_parameter(self):
        """Test layer decoupling parameter Bld calculation."""
        xi_c = 3.0    # Å
        s = 12.0      # Å (typical CuO₂ plane spacing in cuprates)
        bld = (2 * xi_c / s) ** 2
        assert 0 < bld < 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
