# -*- coding: utf-8 -*-
"""
Main Application Entry Point - Bootstraps the application with proper initialization.

This module provides the entry point for the superconductor critical parameters
calculation application. It supports both the legacy UI and the new refactored architecture.

Usage:
    python main.py            # Run with refactored architecture (Main Window)
    python main.py --analysis # Run analysis window directly
    python main.py --legacy   # Run with legacy Aplicacion.py
"""
import sys
import os
from pathlib import Path

# Add paths for imports - must be done before any local imports
SRC_DIR = Path(__file__).parent
BASE_DIR = SRC_DIR.parent
sys.path.insert(0, str(SRC_DIR))  # Add src/ directory first
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'Views'))

from PyQt5 import QtWidgets

from config.constants import APP_CONFIG


def run_main_window():
    """Run the application with the main navigation window."""
    from views.main_window import MainWindowView
    
    app = QtWidgets.QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Superconductor Parameters Calculator")
    app.setApplicationVersion(APP_CONFIG.VERSION)
    app.setOrganizationName("Telematics Research Group")
    
    # Set working directory to Views for relative paths
    os.chdir(str(BASE_DIR / 'Views'))
    
    # Create and show main window
    window = MainWindowView()
    window.show()
    
    # Run event loop
    sys.exit(app.exec_())


def run_analysis_window():
    """Run the analysis window directly with refactored MVP architecture."""
    from views.analysis_window import AnalysisWindow
    
    app = QtWidgets.QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Superconductor Parameters Calculator")
    app.setApplicationVersion(APP_CONFIG.VERSION)
    app.setOrganizationName("Telematics Research Group")
    
    # Set working directory to Views for relative paths
    os.chdir(str(BASE_DIR / 'Views'))
    
    # Create and show main window
    window = AnalysisWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec_())


def run_legacy_app():
    """Run the application with legacy architecture (original Aplicacion.py)."""
    # Change to Views directory for proper relative imports
    os.chdir(str(BASE_DIR / 'Views'))
    
    from Aplicacion import App
    
    app = QtWidgets.QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec_())


def main():
    """
    Main entry point.
    
    Supports command line arguments:
        --analysis: Run analysis window directly
        --legacy: Run with original architecture
        --help: Show help message
    """
    if '--help' in sys.argv or '-h' in sys.argv:
        print(__doc__)
        print("\nOptions:")
        print("  --analysis  Run analysis window directly")
        print("  --legacy    Run with legacy Aplicacion.py architecture")
        print("  --help, -h  Show this help message")
        return
    
    if '--legacy' in sys.argv:
        print("Starting in legacy mode...")
        run_legacy_app()
    elif '--analysis' in sys.argv:
        print("Starting analysis window...")
        run_analysis_window()
    else:
        print("Starting with refactored architecture...")
        run_main_window()


if __name__ == "__main__":
    main()

