# -*- coding: utf-8 -*-
"""
Data Loader Service - Handles loading and parsing experimental data files.
"""
from pathlib import Path
from typing import List, Optional, Tuple

import pandas as pd


class DataLoadError(Exception):
    """Exception raised when data loading fails."""
    pass


class ExcelDataLoader:
    """
    Service for loading and parsing Excel files with experimental data.
    
    Encapsulates all file I/O operations and data parsing logic.
    """
    
    REQUIRED_COLUMNS = ['Temperature (K)', 'Moment (emu)', 'Magnetic Field (Oe)']
    
    def __init__(self):
        self._current_file: Optional[pd.ExcelFile] = None
        self._file_path: Optional[Path] = None
    
    def load_file(self, file_path: str) -> Tuple[List[str], pd.DataFrame]:
        """
        Load an Excel file and return sheet names and first sheet data.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Tuple of (sheet_names, first_sheet_dataframe)
            
        Raises:
            DataLoadError: If file cannot be loaded or is invalid
        """
        path = Path(file_path)
        
        if not path.exists():
            raise DataLoadError(f"File not found: {file_path}")
        
        if path.suffix.lower() not in ['.xlsx', '.xls']:
            raise DataLoadError("Invalid file format. Expected Excel file (.xlsx, .xls)")
        
        try:
            self._current_file = pd.ExcelFile(file_path)
            self._file_path = path
            
            sheet_names = self._current_file.sheet_names
            first_sheet = self.parse_sheet(sheet_names[0])
            
            return sheet_names, first_sheet
            
        except Exception as e:
            raise DataLoadError(f"Error loading file: {str(e)}")
    
    def parse_sheet(self, sheet_name: str) -> pd.DataFrame:
        """
        Parse a specific sheet from the loaded Excel file.
        
        Args:
            sheet_name: Name of the sheet to parse
            
        Returns:
            DataFrame with the sheet data
            
        Raises:
            DataLoadError: If no file is loaded or sheet doesn't exist
        """
        if self._current_file is None:
            raise DataLoadError("No file loaded. Call load_file() first.")
        
        if sheet_name not in self._current_file.sheet_names:
            raise DataLoadError(f"Sheet '{sheet_name}' not found in file.")
        
        return self._current_file.parse(sheet_name)
    
    def validate_columns(self, dataframe: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate that the DataFrame contains required columns.
        
        Args:
            dataframe: DataFrame to validate
            
        Returns:
            Tuple of (is_valid, missing_columns)
        """
        existing_columns = set(dataframe.columns)
        required = set(self.REQUIRED_COLUMNS)
        missing = required - existing_columns
        
        return len(missing) == 0, list(missing)
    
    def get_column_names(self) -> List[str]:
        """Get column names from current file."""
        if self._current_file is None:
            return []
        
        first_sheet = self._current_file.parse(self._current_file.sheet_names[0])
        return list(first_sheet.columns)
    
    def extract_data_range(
        self,
        dataframe: pd.DataFrame,
        start_index: int,
        end_index: int,
        columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Extract a range of data from the DataFrame.
        
        Args:
            dataframe: Source DataFrame
            start_index: Start row index
            end_index: End row index
            columns: Optional list of columns to include
            
        Returns:
            Extracted DataFrame slice
        """
        if columns:
            return dataframe.iloc[start_index:end_index][columns]
        return dataframe.iloc[start_index:end_index]
    
    @property
    def is_loaded(self) -> bool:
        """Check if a file is currently loaded."""
        return self._current_file is not None
    
    @property
    def file_path(self) -> Optional[str]:
        """Get the current file path."""
        return str(self._file_path) if self._file_path else None
