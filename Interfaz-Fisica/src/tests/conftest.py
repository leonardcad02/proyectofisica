# -*- coding: utf-8 -*-
"""
Pytest configuration file.
Sets up paths and fixtures for test discovery.
"""
import sys
from pathlib import Path

# Add src directory to path for imports
SRC_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(SRC_DIR))

# Common fixtures can be added here
