import sys

from PySide6 import QtCore, QtGui
from PySide6 import QtWidgets as Qt
import reacton
from app import QWidget, QVBoxLayout, QLabel, QSlider, QWindow, QContainer
from stretchable.style import Display, AUTO, Style, PCT, FlexDirection


@reacton.component
def App():
    value, set_value = reacton.use_state(4)
    # with QMainWindow(window_title="First React-Qt app") as main:
    with QWindow() as main:
        with QContainer(style={"display": "flex"}):
            QLabel(
                text=f"Value = {value}",
                font=QtGui.QFont("monospace", 14),
                style_sheet="color: blue;",
            )
            QSlider(
                orientation=QtCore.Qt.Horizontal,
                minimum=0,
                maximum=20,
                value=value,
                tick_interval=1,
                on_value_changed=set_value,
            )
    return main


if __name__ == "__main__":
    app = Qt.QApplication(sys.argv)
    with open("app.qss", "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)

    widget, rc = reacton.core.render_fixed(App(), handle_error=False)
    widget.show()
    app.exec()
