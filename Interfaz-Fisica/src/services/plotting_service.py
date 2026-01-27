# -*- coding: utf-8 -*-
"""
Plotting Service - Handles all matplotlib plot generation.
Separates plotting logic from view for better testability and reusability.
"""
from typing import List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from enum import Enum, auto

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.widgets import Cursor, PolygonSelector

# Configure matplotlib
font = {'family': 'arial', 'size': 7}
matplotlib.rc('font', **font)


class PlotType(Enum):
    """Types of plots available."""
    LINE = auto()
    SCATTER = auto()
    MULTI_LINE = auto()
    MULTI_SCATTER = auto()


@dataclass
class PlotConfig:
    """Configuration for a plot."""
    title: str = ""
    xlabel: str = ""
    ylabel: str = ""
    x_lim: Optional[Tuple[float, float]] = None
    y_lim: Optional[Tuple[float, float]] = None
    grid: bool = True
    colors: List[str] = field(default_factory=lambda: ['K', 'G', 'B', 'R', 'C', 'M'])
    marker_size: int = 5
    line_width: float = 1.0
    enable_cursor: bool = False
    cursor_color: str = 'green'


@dataclass
class PlotData:
    """Container for plot data."""
    x: Any  # numpy array or list of arrays
    y: Any  # numpy array or list of arrays
    aux_x: Optional[Any] = None  # Auxiliary data for overlay
    aux_y: Optional[Any] = None


class PlottingService:
    """
    Service for creating and managing matplotlib plots.
    
    This service encapsulates all plotting logic, making it easier to:
    - Test plotting separately from UI
    - Reuse plotting code across different views
    - Maintain consistent plot styling
    """
    
    def __init__(self, parent_widget=None):
        """
        Initialize plotting service.
        
        Args:
            parent_widget: Optional PyQt5 widget to embed the canvas
        """
        self._figure: Optional[Figure] = None
        self._canvas: Optional[FigureCanvas] = None
        self._axes: Optional[Axes] = None
        self._cursor: Optional[Cursor] = None
        self._polygon_selector: Optional[PolygonSelector] = None
        self._cursor_callback: Optional[Callable] = None
        self._parent = parent_widget
    
    def setup(self, parent_widget=None, width: int = 700, height: int = 500):
        """
        Setup the figure and canvas.
        
        Args:
            parent_widget: PyQt5 widget to embed the canvas
            width: Canvas width in pixels
            height: Canvas height in pixels
        """
        self._parent = parent_widget or self._parent
        self._figure = plt.figure()
        self._canvas = FigureCanvas(self._figure)
        
        if self._parent:
            self._canvas.setParent(self._parent)
            self._canvas.setGeometry(0, 0, width, height)
        
        return self._canvas
    
    @property
    def figure(self) -> Optional[Figure]:
        """Get the matplotlib figure."""
        return self._figure
    
    @property
    def canvas(self) -> Optional[FigureCanvas]:
        """Get the FigureCanvas widget."""
        return self._canvas
    
    def clear(self):
        """Clear the current plot."""
        if self._figure:
            self._figure.clear()
        if self._canvas:
            self._canvas.draw()
    
    def plot(
        self,
        data: PlotData,
        config: PlotConfig,
        cursor_callback: Optional[Callable] = None
    ):
        """
        Create a plot with the given data and configuration.
        
        Args:
            data: PlotData object with x, y data
            config: PlotConfig with styling options
            cursor_callback: Optional callback for cursor events
        """
        if self._figure is None:
            raise RuntimeError("Plotting service not initialized. Call setup() first.")
        
        self._figure.clear()
        self._axes = self._figure.add_subplot(1, 1, 1)
        
        # Configure axes
        self._axes.set_title(config.title)
        self._axes.set_xlabel(config.xlabel)
        self._axes.set_ylabel(config.ylabel)
        
        if config.grid:
            self._axes.grid(True)
        
        # Set axis limits if provided
        if config.x_lim:
            self._axes.set_xlim(config.x_lim[0], config.x_lim[1])
        if config.y_lim:
            self._axes.set_ylim(config.y_lim[0], config.y_lim[1])
        
        # Plot main data
        x = np.array(data.x) if not isinstance(data.x, np.ndarray) else data.x
        y = np.array(data.y) if not isinstance(data.y, np.ndarray) else data.y
        
        self._plot_data(x, y, config)
        
        # Plot auxiliary data if provided
        if data.aux_x is not None and len(data.aux_x) > 0:
            self._axes.plot(data.aux_x, data.aux_y, '-o', color='orange', markersize=4)
        
        # Setup cursor if enabled
        if config.enable_cursor and cursor_callback:
            self._setup_cursor(cursor_callback, config.cursor_color)
        
        self._canvas.draw()
    
    def _plot_data(self, x: np.ndarray, y: np.ndarray, config: PlotConfig):
        """
        Plot data based on dimensions.
        
        Args:
            x: X data array
            y: Y data array
            config: Plot configuration
        """
        if len(x.shape) > 1:
            # Multiple data series
            for i in range(x.shape[0]):
                color = config.colors[i % len(config.colors)]
                self._axes.scatter(x[i], y[i], color=color, s=config.marker_size)
        else:
            # Single data series
            self._axes.plot(x, y, linewidth=config.line_width)
    
    def _setup_cursor(self, callback: Callable, color: str):
        """
        Setup interactive cursor.
        
        Args:
            callback: Function to call on cursor events
            color: Cursor color
        """
        self._cursor_callback = callback
        self._cursor = Cursor(
            self._axes,
            useblit=True,
            color=color,
            linewidth=1
        )
        
        # Connect mouse event
        self._canvas.mpl_connect('button_press_event', callback)
    
    def setup_polygon_selector(self, callback: Callable):
        """
        Setup polygon selector for region selection.
        
        Args:
            callback: Function to call on selection
        """
        if self._axes is None:
            raise RuntimeError("No axes available. Call plot() first.")
        
        self._polygon_selector = PolygonSelector(
            self._axes,
            callback,
            props={'color': 'gray'}
        )
    
    def add_horizontal_line(self, y: float, color: str = 'g', x_max: float = 70):
        """
        Add a horizontal line to the current plot.
        
        Args:
            y: Y position of the line
            color: Line color
            x_max: Maximum x extent (as fraction 0-1)
        """
        if self._axes:
            self._axes.axhline(y, color=color, xmax=x_max)
            self._canvas.draw()
    
    def add_vertical_line(self, x: float, color: str = 'g', y_max: float = 1.0):
        """
        Add a vertical line to the current plot.
        
        Args:
            x: X position of the line
            color: Line color
            y_max: Maximum y extent (as fraction 0-1)
        """
        if self._axes:
            self._axes.axvline(x, color=color, ymax=y_max)
            self._canvas.draw()
    
    def save_figure(self, file_path: str, dpi: int = 150, bbox_inches: str = 'tight'):
        """
        Save the current figure to a file.
        
        Args:
            file_path: Output file path
            dpi: Resolution in dots per inch
            bbox_inches: Bounding box ('tight' to minimize whitespace)
        """
        if self._figure:
            self._figure.savefig(file_path, dpi=dpi, bbox_inches=bbox_inches)
    
    def show_in_new_window(self, x: np.ndarray, y: np.ndarray, title: str = ""):
        """
        Show data in a new matplotlib window (for zoom functionality).
        
        Args:
            x: X data
            y: Y data
            title: Window title
        """
        colors = ['K', 'B', 'G']
        
        fig = plt.figure(figsize=(8, 5))
        ax = fig.add_subplot(1, 1, 1)
        
        if title:
            ax.set_title(title)
        
        if len(x.shape) > 1:
            for i in range(x.shape[0]):
                ax.scatter(x[i], y[i], color=colors[i % len(colors)], s=5)
        else:
            ax.plot(x, y)
        
        ax.grid(True)
        plt.show()
    
    def create_plot_labels(self, title: str, xlabel: str, ylabel: str) -> List[str]:
        """
        Create a labels list for use with plotting functions.
        
        Args:
            title: Plot title
            xlabel: X axis label
            ylabel: Y axis label
            
        Returns:
            List of [title, xlabel, ylabel]
        """
        return [title, xlabel, ylabel]


# Convenience functions for common plot configurations
def create_zfc_config() -> PlotConfig:
    """Create configuration for ZFC magnetization plot."""
    return PlotConfig(
        title='',
        xlabel='T (K)',
        ylabel='M (emu/g)',
        grid=True
    )


def create_tc_config() -> PlotConfig:
    """Create configuration for Tc calculation plot."""
    return PlotConfig(
        title='',
        xlabel='T (K)',
        ylabel='M (emu/g)',
        grid=True
    )


def create_tco_config(with_cursor: bool = False) -> PlotConfig:
    """Create configuration for Tco calculation plot."""
    return PlotConfig(
        title='',
        xlabel='T (K)',
        ylabel='-T/Δχ (K)',
        grid=True,
        enable_cursor=with_cursor
    )


def create_coherence_config() -> PlotConfig:
    """Create configuration for coherence length plot."""
    return PlotConfig(
        title='',
        xlabel='(T-Tco)/Tco',
        ylabel='(T/Δχ)²',
        grid=True,
        enable_cursor=True
    )


def create_dimensionality_config() -> PlotConfig:
    """Create configuration for dimensionality plot."""
    return PlotConfig(
        title='',
        xlabel='Log(T-Tc0)/Tc0',
        ylabel='Log(-Δχ/T)',
        grid=True,
        enable_cursor=True
    )
