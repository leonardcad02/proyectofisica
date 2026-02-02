# 🔬 Refactorización del Proyecto de Parámetros Críticos en Superconductores

## 📋 Evaluación del Código Original

### Problemas Identificados

| Categoría | Problema | Severidad | Impacto |
|-----------|----------|-----------|---------|
| **Arquitectura** | Clase monolítica de 1374 líneas | 🔴 Alta | Mantenimiento imposible |
| **SOLID - SRP** | Una clase maneja UI + lógica + DB + exportación | 🔴 Alta | No escalable |
| **SOLID - OCP** | Código difícil de extender sin modificar | 🟠 Media | Nuevas features difíciles |
| **SOLID - DIP** | Dependencias hardcodeadas | 🟠 Media | Testing difícil |
| **Código Duplicado** | Validaciones repetidas en cada método | 🟠 Media | Errores fáciles |
| **Sin Type Hints** | Falta de tipado estático | 🟡 Baja | IDE no ayuda |
| **Constantes** | Valores físicos dispersos | 🟠 Media | Propenso a errores |

### Métricas del Código Original

```
📁 Aplicacion.py
   - Líneas: 1374
   - Métodos: ~25
   - Variables de instancia: ~45
   - Cyclomatic Complexity: Alta
   - Cohesión: Baja
   - Acoplamiento: Alto
```

---

## 🏗️ Nueva Arquitectura: MVP (Model-View-Presenter)

### ¿Por qué MVP?

1. **Separación clara de responsabilidades**
2. **Views testables sin UI**
3. **Ideal para aplicaciones de escritorio (PyQt5)**
4. **Reutilización de lógica de negocio**

### Estructura de Directorios

```
src/
├── main.py                              # Punto de entrada
├── config/
│   ├── __init__.py
│   ├── constants.py                     # Constantes físicas
│   └── settings.py                      # Configuración app
├── models/                              # Capa de Dominio
│   ├── __init__.py
│   ├── superconductor.py               # Entidades de dominio
│   └── calculations/
│       ├── __init__.py
│       ├── critical_temperature.py     # Cálculos Tc, Tirr, Tco
│       ├── coherence_length.py         # Longitud coherencia
│       └── dimensionality.py           # Dimensionalidad
├── views/                               # Capa de Presentación
│   ├── __init__.py
│   ├── analysis_view.py                # Vista de análisis
│   └── ui/                             # Archivos generados
├── presenters/                          # Coordinadores
│   ├── __init__.py
│   └── analysis_presenter.py           # Lógica de presentación
├── services/                            # Capa de Servicios
│   ├── __init__.py
│   ├── data_loader.py                  # Carga de archivos
│   ├── database_service.py             # Repositorio DB
│   └── export_service.py               # Exportación CSV/PDF
└── utils/                               # Utilidades
    ├── __init__.py
    └── validators.py                   # Validaciones
```

---

## 🎯 Patrones de Diseño Aplicados

### 1. **MVP (Model-View-Presenter)**
```
┌─────────┐     ┌───────────┐     ┌─────────┐
│  View   │◄────│ Presenter │────►│  Model  │
│ (PyQt5) │     │           │     │ (Logic) │
└─────────┘     └───────────┘     └─────────┘
     │               ▲
     └───────────────┘
       User Events
```

### 2. **Repository Pattern**
- Abstrae el acceso a datos
- Facilita testing con mocks
- Permite cambiar DB sin modificar lógica

### 3. **Strategy Pattern**
- Diferentes tipos de cálculos encapsulados
- Fácil agregar nuevos cálculos

### 4. **Dependency Injection**
- Presenter recibe View por constructor
- Facilita testing unitario

---

## 📝 Principios SOLID Aplicados

### Single Responsibility (SRP)
```python
# ANTES: Una clase hace todo
class App:
    def _zfc(self): ...
    def _tc(self): ...
    def _save_to_db(self): ...
    def _export_csv(self): ...

# DESPUÉS: Cada clase una responsabilidad
class CriticalTemperatureCalculator:
    def calculate_tc(self): ...

class SuperconductorRepository:
    def save_sample(self): ...

class ExportService:
    def export_to_csv(self): ...
```

### Open/Closed (OCP)
```python
# Fácil agregar nuevos cálculos sin modificar existentes
class CalculationType(Enum):
    ZFC = auto()
    TC = auto()
    TIRR = auto()
    # Agregar nuevos tipos aquí...
```

### Liskov Substitution (LSP)
```python
# Todas las calculadoras siguen misma interfaz
class BaseCalculator(Protocol):
    def calculate(self, data) -> Result: ...
```

### Interface Segregation (ISP)
```python
# Protocolo específico para lo que el Presenter necesita
class AnalysisPresenterProtocol:
    def show_error(self, title: str, message: str) -> None: ...
    def update_results(self, text: str) -> None: ...
```

### Dependency Inversion (DIP)
```python
# Presenter depende de abstracción, no de implementación concreta
class AnalysisPresenter:
    def __init__(self, view: AnalysisPresenterProtocol):
        self._view = view  # Abstracción
```

---

## ✅ Beneficios de la Refactorización

| Aspecto | Antes | Después |
|---------|-------|---------|
| **Testing** | Imposible sin UI | Tests unitarios completos |
| **Mantenimiento** | 1 archivo de 1374 líneas | Múltiples módulos < 200 líneas |
| **Escalabilidad** | Difícil agregar features | Arquitectura extensible |
| **Reutilización** | Código duplicado | Componentes reutilizables |
| **Debug** | Complejo rastrear errores | Módulos aislados |
| **Documentación** | Sin estructura | Autodocumentado |

---

## 🚀 Estado de la Migración

### Fase 1: Configuración ✅
- [x] Crear estructura de directorios
- [x] Configurar constantes físicas (`config/constants.py`)
- [x] Crear archivos `__init__.py`

### Fase 2: Modelos ✅
- [x] Crear `SuperconductorSample` (`models/superconductor.py`)
- [x] Crear `ExperimentalData` 
- [x] Implementar `CriticalTemperatureCalculator` (`models/calculations/critical_temperature.py`)
- [x] Implementar `CoherenceLengthCalculator` (`models/calculations/coherence_length.py`)

### Fase 3: Servicios ✅
- [x] `ExcelDataLoader` (`services/data_loader.py`)
- [x] `SuperconductorRepository` (`services/database_service.py`)
- [x] `CSVExporter` & `PDFExporter` (`services/export_service.py`)
- [x] `PlottingService` (`services/plotting_service.py`)

### Fase 4: Presentadores ✅
- [x] `AnalysisPresenter` (`presenters/analysis_presenter.py`)
- [x] `ReportsPresenter` (`views/reports_view.py`)
- [x] `DatabasePresenter` (`views/database_view.py`)
- [x] `MainWindowPresenter` (`views/main_window.py`)
- [x] `HelpPresenter` (`views/help_view.py`)

### Fase 5: Vistas ✅
- [x] `AnalysisView` (base) (`views/analysis_view.py`)
- [x] `AnalysisWindow` - Conecta con UI existente (`views/analysis_window.py`)
- [x] `ReportsDialog` (`views/reports_view.py`)
- [x] `DatabaseView` (`views/database_view.py`)
- [x] `MainWindowView` (`views/main_window.py`)
- [x] `HelpView` (`views/help_view.py`)

### Fase 6: Utilidades ✅
- [x] `InputValidator` (`utils/validators.py`)
- [x] `RangeValidator`
- [x] `NumericValidator`

### Fase 7: Testing (Pendiente)
- [ ] Tests unitarios para calculadoras
- [ ] Tests para servicios
- [ ] Tests de integración

---

## � Estructura Final del Proyecto

```
src/
├── main.py                              # Punto de entrada principal
├── __init__.py
├── config/
│   ├── __init__.py
│   └── constants.py                     # Constantes físicas (Φ₀, μ₀, kB)
├── models/
│   ├── __init__.py
│   ├── superconductor.py               # SuperconductorSample, ExperimentalData
│   └── calculations/
│       ├── __init__.py
│       ├── critical_temperature.py     # CriticalTemperatureCalculator
│       └── coherence_length.py         # CoherenceLengthCalculator
├── views/
│   ├── __init__.py
│   ├── analysis_view.py                # AnalysisView (protocolo base)
│   ├── analysis_window.py              # AnalysisWindow (integración UI)
│   ├── reports_view.py                 # ReportsDialog + ReportsPresenter
│   ├── database_view.py                # DatabaseView + DatabasePresenter
│   ├── main_window.py                  # MainWindowView + MainWindowPresenter
│   └── help_view.py                    # HelpView + HelpPresenter
├── presenters/
│   ├── __init__.py
│   └── analysis_presenter.py           # AnalysisPresenter
├── services/
│   ├── __init__.py
│   ├── data_loader.py                  # ExcelDataLoader
│   ├── database_service.py             # SuperconductorRepository
│   ├── export_service.py               # CSVExporter, PDFExporter
│   └── plotting_service.py             # PlottingService
└── utils/
    ├── __init__.py
    └── validators.py                   # InputValidator, RangeValidator, etc.
```

---

## 🏃 Cómo Ejecutar la Aplicación

```bash
# Con la nueva arquitectura (ventana principal de navegación)
cd Interfaz-Fisica/src
python main.py

# Abrir directamente la ventana de análisis
python main.py --analysis

# Modo legacy (código original)
python main.py --legacy

# Ayuda
python main.py --help
```

---

## �📦 Dependencias Recomendadas

```requirements.txt
# Core
PyQt5>=5.15.0
numpy>=1.21.0
pandas>=1.3.0
matplotlib>=3.4.0
scikit-learn>=0.24.0
openpyxl>=3.0.0        # Para leer archivos Excel

# Testing
pytest>=7.0.0
pytest-qt>=4.0.0
pytest-cov>=3.0.0

# Code Quality
mypy>=0.900
black>=22.0.0
isort>=5.0.0
pylint>=2.0.0

# Documentation
sphinx>=4.0.0
```

---

## 📚 Referencias

- [Clean Architecture - Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [MVP Pattern in Desktop Apps](https://martinfowler.com/eaaDev/uiArchs.html)
- [SOLID Principles](https://en.wikipedia.org/wiki/SOLID)
- [PyQt5 Best Practices](https://www.riverbankcomputing.com/static/Docs/PyQt5/)

---

## 👨‍💻 Autor

**Cristian Leonardo Cárdenas García**  
Grupo de Investigación Telematics  
Universidad Pedagógica y Tecnológica de Colombia

---

*Documentación generada: Enero 2026*
*Última actualización: Refactorización completa MVP*

