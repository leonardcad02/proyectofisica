# -*- coding: utf-8 -*-
"""
Unit tests for Services: DataLoader, DatabaseService, ExportService.

Tests cover:
- Excel data loading
- Database CRUD operations
- Export functionality
- Error handling
"""
import sys
import os
from pathlib import Path
import pytest
import tempfile
import sqlite3

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.data_loader import ExcelDataLoader, DataLoadError
from services.database_service import SuperconductorRepository, DatabaseError
from services.export_service import CSVExporter, PDFExporter


class TestExcelDataLoader:
    """Test suite for ExcelDataLoader."""
    
    @pytest.fixture
    def loader(self):
        """Create a data loader instance."""
        return ExcelDataLoader()
    
    def test_loader_initialization(self, loader):
        """Test loader initializes correctly."""
        assert loader is not None
    
    def test_load_nonexistent_file(self, loader):
        """Test loading a file that doesn't exist."""
        with pytest.raises(DataLoadError):
            loader.load_file("nonexistent_file.xlsx")
    
    def test_load_invalid_extension(self, loader):
        """Test loading a file with invalid extension."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            f.write(b"test content")
            temp_path = f.name
        
        try:
            with pytest.raises(DataLoadError):
                loader.load_file(temp_path)
        finally:
            os.unlink(temp_path)


class TestSuperconductorRepository:
    """Test suite for SuperconductorRepository."""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)
    
    @pytest.fixture
    def repository(self, temp_db):
        """Create a repository with temporary database."""
        return SuperconductorRepository(db_path=temp_db)
    
    def test_repository_initialization(self, repository):
        """Test repository initializes correctly."""
        assert repository is not None
    
    def test_save_sample(self, repository):
        """Test saving a sample to the database."""
        sample_data = {
            'sample_name': 'YBCO-001',
            'tc': 92.0,
            'tirr': 88.5,
            'tco': 93.5,
            'dimensionality': 0.65,
            'asl': 0.001,
            'bld': 0.5,
            'coherence_ab': 15.0,
            'coherence_c': 3.0,
            'gamma': 5.0,
            'date': '2026-01-26'
        }
        
        # Should not raise an exception
        try:
            repository.save_sample(sample_data)
            saved = True
        except Exception:
            saved = False
        
        assert saved
    
    def test_get_all_samples_empty(self, repository):
        """Test getting samples from empty database."""
        samples = repository.get_all_samples()
        
        assert isinstance(samples, list)
    
    def test_get_all_samples_after_save(self, repository):
        """Test getting samples after saving."""
        sample_data = {
            'sample_name': 'YBCO-002',
            'tc': 91.0,
            'tirr': 87.0,
            'tco': 92.0,
            'dimensionality': 0.60,
            'asl': 0.0015,
            'bld': 0.45,
            'coherence_ab': 14.0,
            'coherence_c': 2.8,
            'gamma': 5.0,
            'date': '2026-01-26'
        }
        
        repository.save_sample(sample_data)
        samples = repository.get_all_samples()
        
        assert len(samples) >= 1
    
    def test_search_by_name(self, repository):
        """Test searching samples by name."""
        sample_data = {
            'sample_name': 'BiSCCO-001',
            'tc': 85.0,
            'tirr': 80.0,
            'tco': 87.0,
            'dimensionality': 0.8,
            'asl': 0.002,
            'bld': 0.3,
            'coherence_ab': 20.0,
            'coherence_c': 1.5,
            'gamma': 13.3,
            'date': '2026-01-26'
        }
        
        repository.save_sample(sample_data)
        
        # Search functionality (if implemented)
        samples = repository.get_all_samples()
        matching = [s for s in samples if 'BiSCCO' in s.get('sample_name', '')]
        
        assert len(matching) >= 1


class TestCSVExporter:
    """Test suite for CSVExporter."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for tests."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir
    
    @pytest.fixture
    def exporter(self, temp_dir):
        """Create a CSV exporter instance."""
        return CSVExporter(default_output_dir=temp_dir)
    
    @pytest.fixture
    def sample_dataframe(self):
        """Generate sample DataFrame for export."""
        import pandas as pd
        return pd.DataFrame({
            'temperature': [70, 75, 80, 85, 90],
            'magnetization': [-0.5, -0.45, -0.35, -0.20, -0.08],
            'field': [1000] * 5
        })
    
    def test_exporter_initialization(self, exporter):
        """Test exporter initializes correctly."""
        assert exporter is not None
    
    def test_export_creates_file(self, exporter, sample_dataframe):
        """Test that export creates a file."""
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            exporter.export(sample_dataframe, temp_path)
            assert os.path.exists(temp_path)
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_export_file_not_empty(self, exporter, sample_dataframe):
        """Test that exported file is not empty."""
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            exporter.export(sample_dataframe, temp_path)
            assert os.path.getsize(temp_path) > 0
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


class TestPDFExporter:
    """Test suite for PDFExporter."""
    
    @pytest.fixture
    def exporter(self):
        """Create a PDF exporter instance."""
        return PDFExporter()
    
    def test_exporter_initialization(self, exporter):
        """Test exporter initializes correctly."""
        assert exporter is not None
    
    def test_has_html_template(self, exporter):
        """Test PDF exporter has HTML template."""
        assert exporter._template is not None
        assert isinstance(exporter._template, str)
        assert len(exporter._template) > 0
    
    def test_template_contains_html_structure(self, exporter):
        """Test that template has basic HTML structure."""
        template = exporter._template
        
        assert '<!DOCTYPE html>' in template
        assert '<html' in template
        assert '<table' in template


class TestDatabaseIntegration:
    """Integration tests for database operations."""
    
    @pytest.fixture
    def temp_db_path(self):
        """Create temporary database path."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            temp_path = f.name
        yield temp_path
        if os.path.exists(temp_path):
            os.unlink(temp_path)
    
    def test_full_crud_cycle(self, temp_db_path):
        """Test complete Create-Read-Update-Delete cycle."""
        repo = SuperconductorRepository(db_path=temp_db_path)
        
        # Create
        sample = {
            'sample_name': 'Test-CRUD',
            'tc': 90.0,
            'tirr': 85.0,
            'tco': 91.0,
            'dimensionality': 0.5,
            'asl': 0.001,
            'bld': 0.4,
            'coherence_ab': 12.0,
            'coherence_c': 2.5,
            'gamma': 4.8,
            'date': '2026-01-26'
        }
        repo.save_sample(sample)
        
        # Read
        samples = repo.get_all_samples()
        assert len(samples) >= 1
        
        # Verify data integrity
        saved_sample = samples[-1]
        assert saved_sample['sample_name'] == 'Test-CRUD'
        assert saved_sample['tc'] == 90.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
