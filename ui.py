"""
UI components for stock tracker.
"""

import sys
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg, NavigationToolbar2QT
from PyQt5 import QtWidgets, QtCore


class ScrollablePlotWindow(QtWidgets.QMainWindow):
    """
    Qt window with scrollable matplotlib figure.
    """
    def __init__(self, fig, title="Stock Tracker"):
        super().__init__()
        self.setWindowTitle(title)

        # Get screen dimensions
        screen = QtWidgets.QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()

        # Set window size to 90% of screen size
        window_width = int(screen_width * 0.9)
        window_height = int(screen_height * 0.9)
        self.resize(window_width, window_height)

        # Center window on screen
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.move(x, y)

        # Create main widget
        main_widget = QtWidgets.QWidget()
        self.setCentralWidget(main_widget)

        # Create layout
        layout = QtWidgets.QVBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Create canvas
        canvas = FigureCanvasQTAgg(fig)

        # Create scroll area - IMPORTANT: setWidgetResizable must be False
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(False)  # Don't resize content to fit!
        scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)

        # Get figure size in pixels
        dpi = fig.dpi
        fig_width_inches, fig_height_inches = fig.get_size_inches()
        fig_width_pixels = int(fig_width_inches * dpi)
        fig_height_pixels = int(fig_height_inches * dpi)

        # Set canvas to fixed size based on figure dimensions
        canvas.setFixedSize(fig_width_pixels, fig_height_pixels)

        # Set canvas as scroll area widget
        scroll_area.setWidget(canvas)
        layout.addWidget(scroll_area)

        # Add navigation toolbar at the bottom
        toolbar = NavigationToolbar2QT(canvas, self)
        layout.addWidget(toolbar)

        # Draw the figure
        canvas.draw()


def show_figure_with_scrollbar(fig, title="Stock Tracker"):
    """
    Display matplotlib figure in a scrollable Qt window.

    Args:
        fig: Matplotlib figure to display
        title: Window title
    """
    # Create Qt application
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)

    # Create and show window
    window = ScrollablePlotWindow(fig, title)
    window.show()

    # Run event loop
    sys.exit(app.exec_())
