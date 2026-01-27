# 🔬 Superconductor Critical Parameters Analyzer

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/PyQt5-5.15+-green.svg" alt="PyQt5">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/Tests-77%20passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Coverage-59%25-orange.svg" alt="Coverage">
</p>

**Desktop application for analyzing and calculating critical parameters in high-temperature superconductors (HTSC).**

This scientific tool processes experimental magnetization data to extract key superconducting properties including critical temperatures (Tc, Tirr, Tco), coherence lengths (ξab, ξc), and dimensionality parameters.

---

## 📋 Table of Contents

- [Features](#-features)
- [Scientific Background](#-scientific-background)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage Guide](#-usage-guide)
- [Project Architecture](#-project-architecture)
- [Testing](#-testing)
- [Contributing](#-contributing)
- [License](#-license)
- [Credits](#-credits)

---

## ✨ Features

- **Critical Temperature Analysis**
  - Calculate Tc (critical temperature) via linear regression intersection
  - Determine Tirr (irreversibility temperature) from FC/ZFC divergence
  - Extract Tco (onset critical temperature) from linear extrapolation

- **Coherence Length Calculations**
  - In-plane coherence length (ξab)
  - Out-of-plane coherence length (ξc)
  - Anisotropy ratio (γ = ξab/ξc)

- **Dimensionality Analysis**
  - Calculate dimensionality parameter from log-log fitting
  - Distinguish between 2D and 3D superconducting behavior

- **Data Management**
  - Import experimental data from Excel files (.xlsx, .xls)
  - SQLite database for storing analysis results
  - Export to CSV and PDF formats

- **Interactive Visualization**
  - Real-time plotting with matplotlib
  - Interactive region selection for analysis
  - Publication-ready graph exports

---

## 🔬 Scientific Background

### Critical Temperatures

High-temperature superconductors exhibit three characteristic temperatures:

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| **Tc** | Critical temperature where superconductivity begins | 77-135 K |
| **Tirr** | Irreversibility temperature (FC/ZFC split) | < Tc |
| **Tco** | Onset temperature (first deviation from normal state) | > Tc |

### Coherence Length

The coherence length (ξ) represents the spatial extent of Cooper pairs:

$$\xi_{ab}(0) = \sqrt{\frac{\Phi_0}{2\pi B_{c2,c}(0)}}$$

$$\xi_c(0) = \sqrt{\frac{\Phi_0}{2\pi B_{c2,ab}(0)}}$$

Where:
- $\Phi_0 = 2.067833636 \times 10^{-15}$ Wb (flux quantum)
- $B_{c2}$ = upper critical field

### Physical Constants Used

| Constant | Symbol | Value |
|----------|--------|-------|
| Flux Quantum | Φ₀ | 2.067833636 × 10⁻¹⁵ Wb |
| Vacuum Permeability | μ₀ | 1.256637061 × 10⁻⁶ H/m |
| Boltzmann Constant | kB | 1.380648 × 10⁻²³ J/K |

---

## 💻 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git (optional, for cloning)

### Step 1: Clone the Repository

```bash
git clone https://github.com/leonardcad02/proyectofisica.git
cd proyectofisica
```

Or download and extract the ZIP file from GitHub.

### Step 2: Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install PyQt5 numpy pandas matplotlib scikit-learn openpyxl
```

### Step 4: Verify Installation

```bash
cd Interfaz-Fisica/src
python main.py
```

---

## 🚀 Quick Start

### Basic Usage

1. **Launch the application:**
   ```bash
   cd Interfaz-Fisica/src
   python main.py
   ```

2. **Load your data:**
   - Click "Open File" → Select your Excel file
   - Choose the sheet containing your measurements

3. **Configure parameters:**
   - Enter sample name
   - Input sample mass (mg)
   - Set magnetic field value (Oe)

4. **Run analysis:**
   - Click "ZFC" to plot Zero Field Cooled data
   - Select regions for Tc calculation
   - Click "Calculate" to obtain results

### Command Line Options

```bash
# Standard mode (new architecture)
python main.py

# Analysis window directly
python main.py --analysis

# Legacy mode (original UI)
python main.py --legacy
```

---

## 📖 Usage Guide

### Data Format Requirements

Your Excel file should contain columns:
- **Temperature (K)**: Temperature measurements
- **Moment (emu)**: Magnetic moment measurements
- **Magnetic Field (Oe)**: Applied field values

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    ANALYSIS WORKFLOW                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Load Data ──► 2. Plot ZFC ──► 3. Select Regions         │
│       │                               │                      │
│       ▼                               ▼                      │
│  Excel File          ┌────────────────────────────┐          │
│  (.xlsx)             │  Interactive Graph         │          │
│                      │  • Zoom/Pan                │          │
│                      │  • Region Selection        │          │
│                      └────────────────────────────┘          │
│                               │                              │
│                               ▼                              │
│  4. Calculate Tc ◄──► 5. Calculate Tirr ◄──► 6. Calculate   │
│       │                    │                    Tco          │
│       ▼                    ▼                     │           │
│  ┌─────────────────────────────────────────────────┐         │
│  │           CRITICAL PARAMETERS                   │         │
│  │  • Tc = 92.5 K    • Tirr = 88.2 K              │         │
│  │  • Tco = 93.8 K   • ξab = 15.2 Å               │         │
│  │  • ξc = 3.1 Å     • γ = 4.9                    │         │
│  └─────────────────────────────────────────────────┘         │
│                               │                              │
│                               ▼                              │
│  7. Export Results ──► 8. Save to Database                   │
│       │                      │                               │
│       ▼                      ▼                               │
│    CSV/PDF              SQLite DB                            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Calculating Critical Temperatures

#### Tc (Critical Temperature)
1. Plot ZFC curve
2. Select linear region in normal phase (above transition)
3. Select linear region in superconducting phase (below transition)
4. Tc = intersection of two regression lines

#### Tirr (Irreversibility Temperature)
1. Plot both FC and ZFC curves
2. Click on the point where curves diverge
3. Temperature at divergence = Tirr

#### Tco (Onset Temperature)
1. On ZFC curve, select two points in the transition onset
2. Linear extrapolation to x-axis = Tco

---

## 🏗️ Project Architecture

The project follows the **MVP (Model-View-Presenter)** pattern for clean separation of concerns:

```
Interfaz-Fisica/
├── src/                          # New modular architecture
│   ├── main.py                   # Application entry point
│   ├── config/
│   │   └── constants.py          # Physical constants & app config
│   ├── models/
│   │   ├── superconductor.py     # Domain models (dataclasses)
│   │   └── calculations/
│   │       ├── critical_temperature.py  # Tc, Tirr, Tco calculations
│   │       └── coherence_length.py      # ξab, ξc, γ calculations
│   ├── views/
│   │   ├── main_window.py        # Main application window
│   │   ├── analysis_window.py    # Analysis interface
│   │   ├── database_view.py      # Database browser
│   │   ├── reports_view.py       # Report generation
│   │   └── help_view.py          # Help documentation
│   ├── presenters/
│   │   └── analysis_presenter.py # Business logic coordinator
│   ├── services/
│   │   ├── data_loader.py        # Excel file handling
│   │   ├── database_service.py   # SQLite operations
│   │   ├── export_service.py     # CSV/PDF export
│   │   └── plotting_service.py   # Matplotlib integration
│   ├── utils/
│   │   └── validators.py         # Input validation
│   └── tests/                    # Unit tests
│       ├── test_critical_temperature.py
│       ├── test_coherence_length.py
│       ├── test_services.py
│       └── test_validators.py
├── Views/                        # Legacy UI files (PyQt Designer)
├── Database/                     # SQLite database storage
├── Archivos_csv/                 # CSV export directory
└── Img/                          # Application images
```

### Design Patterns Used

| Pattern | Purpose | Implementation |
|---------|---------|----------------|
| **MVP** | Separation of concerns | Views ↔ Presenters ↔ Models |
| **Repository** | Data access abstraction | `SuperconductorRepository` |
| **Service Layer** | Business logic encapsulation | `*Service` classes |
| **Factory** | Object creation | Calculator instantiation |
| **Singleton** | Shared configuration | `PHYSICAL_CONSTANTS` |

---

## 🧪 Testing

### Run All Tests

```bash
cd Interfaz-Fisica/src
python -m pytest tests/ -v
```

### Run with Coverage

```bash
python -m pytest tests/ --cov=models --cov=services --cov=utils --cov-report=term
```

### Current Test Status

```
========================= test session starts =========================
collected 77 items

tests/test_coherence_length.py      ..................     [ 23%]
tests/test_critical_temperature.py  ..............         [ 41%]
tests/test_services.py              ...............        [ 61%]
tests/test_validators.py            ..............................  [100%]

========================= 77 passed in 5.49s ==========================
```

### Test Coverage

| Module | Coverage |
|--------|----------|
| `utils/validators.py` | 88% |
| `models/superconductor.py` | 77% |
| `services/database_service.py` | 74% |
| `models/calculations/coherence_length.py` | 50% |
| **Total** | **59%** |

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Setup

```bash
# Install development dependencies
pip install pytest pytest-cov

# Run tests before committing
python -m pytest tests/ -v

# Check code style (optional)
pip install flake8
flake8 src/
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Credits

**Author:** Cristian Leonardo Cárdenas García  
**Email:** leonardcad02@gmail.com  
**Version:** 1.0.0

### Contributors

- Grupo de Investigación Telematics
- Indry Milena
- Miguel Angel Mendoza

### Acknowledgments
- Universidad Pedagogica y Tecnologica de Colombia
- Physics Department - Superconductivity Research Group
- PyQt5 and matplotlib communities

---

<p align="center">
  <i>Made with ❤️ for the superconductivity research community</i>
</p>
