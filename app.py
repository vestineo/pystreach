from typing import Any, Callable, Generic, TypeVar

import reacton
from PySide6 import QtWidgets as Qt
from reacton.core import ComponentFunction, ComponentWidget

import web_layout as wl
import web_style as ws

W = TypeVar("W")  # used for widgets
T = TypeVar("T")  # used for widgets


def snake_to_setter(name):
    parts = name.split("_")
    name = "".join([k.title() for k in parts])
    return f"set{name}"


def snake_to_camel(name):
    parts = name.split("_")
    name = parts[0] + "".join([k.title() for k in parts[1:]])
    return name


class Element(Generic[T], reacton.core.Element[T]):
    def add_children(self, children):
        if (
            len(children) == 1
            and isinstance(children[0].component, ComponentFunction)
            and children[0].component.name.endswith("Layout")
        ):
            self.kwargs["layout"] = children[0]

        elif (
            isinstance(self.component, ComponentWidget)
            and self.component.widget == Qt.QMainWindow
        ):
            self.kwargs["central_widget"] = children[0]
        else:
            import pdb

            pdb.set_trace()

    def _create_widget(self, kwargs):
        kwargs, listeners = self._split_kwargs(kwargs)
        assert isinstance(self.component, ComponentWidget)
        widget = self.component.widget()
        for name, value in kwargs.items():
            if name == "style":
                node_style, visual_style = ws.separate_styles(value)
                widget.setStyleSheet(visual_style)
                widget.setNodeStyle(node_style)

                continue
            if name == "className":
                widget.setProperty("class", value)
                continue

            self._update_widget_prop(widget, name, value)
        for name, callback in listeners.items():
            self._add_widget_event_listener(widget, name, callback)
        return widget, []

    def _get_widget_args(self):
        return []

    def _update_widget_prop(self, widget, name, value):
        name = snake_to_setter(name)
        try:
            method = getattr(widget, name)
            method(value)

        except AttributeError:
            # setChildren gets treated differently
            # in layouts
            if name != "setChildren":
                raise

    def _update_widget(
        self, widget: Qt.QWidget, el_prev: "Element[Any]", kwargs
    ):
        args: Any = []
        for name, value in kwargs.items():
            if name.startswith("on_") and name not in args:
                self._update_widget_event_listener(
                    widget, name, value, el_prev.kwargs.get(name)
                )
            else:
                self._update_widget_prop(widget, name, value)

    def _add_widget_event_listener(
        self, widget: Qt.QWidget, name: str, callback: Callable
    ):
        target_name = snake_to_camel(name[3:])

        signal = getattr(widget, target_name)
        signal.connect(callback)

    def _remove_widget_event_listener(
        self, widget: Qt.QWidget, name: str, callback: Callable
    ):
        target_name = snake_to_camel(name[3:])
        signal = getattr(widget, target_name)
        signal.disconnect(callback)


def QMainWindow(window_title="React-Qt", **kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QMainWindow)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QWidget(**kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QWidget)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QPushButton(text="Push button", **kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QPushButton)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QFrame(**kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QFrame)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, **kwargs)


def QLabel(**kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QLabel)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QLineEdit(**kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QLineEdit)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QSlider(**kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QSlider)
    kwargs = {**locals(), **kwargs}
    del kwargs["comp"]
    del kwargs["kwargs"]
    return Element(comp, kwargs=kwargs)


def QVBoxLayoutRaw(children=[], **kwargs):
    comp = reacton.core.ComponentWidget(widget=Qt.QVBoxLayout)
    kwargs = {"children": children, **kwargs}

    def add_children():
        widgets = [reacton.get_widget(child) for child in children]
        layout_widget: Qt.QLayout = reacton.get_widget(layout)
        for i in range(layout_widget.count()):
            widget = layout_widget.itemAt(0).widget()
            layout_widget.removeWidget(widget)
        for widget in widgets:
            layout_widget.addWidget(widget)

    reacton.use_effect(add_children, children)
    # del kwargs["comp"]
    # del kwargs["kwargs"]
    layout = Element(comp, kwargs=kwargs)
    return layout


@reacton.component
def QVBoxLayout(**kwargs):
    layout = QVBoxLayoutRaw(**kwargs)

    return layout


def QWindowRaw(children=[], **kwargs):
    comp = reacton.core.ComponentWidget(widget=wl.Window)
    kwargs = {"children": children, **kwargs}

    def add_children():
        widgets = [reacton.get_widget(child) for child in children]
        layout_widget = reacton.get_widget(layout)
        web_layout = layout_widget.layout()

        for i in range(web_layout.count()):
            widget = web_layout.itemAt(0).widget()
            layout_widget.remove_widget(widget)
            web_layout.takeAt(0)

        for widget in widgets:
            layout_widget.add_widget(widget)

    reacton.use_effect(add_children, children)
    # del kwargs["comp"]
    # del kwargs["kwargs"]
    layout = Element(comp, kwargs=kwargs)
    return layout


@reacton.component
def QWindow(**kwargs):
    layout = QWindowRaw(**kwargs)
    # print(kwargs)
    return layout


def QContainerRaw(children=[], **kwargs):
    comp = reacton.core.ComponentWidget(widget=wl.QContainer)
    kwargs = {"children": children, **kwargs}

    def add_children():
        widgets = [reacton.get_widget(child) for child in children]
        layout_widget = reacton.get_widget(layout)
        web_layout = layout_widget.layout()

        for i in range(web_layout.count()):
            widget = web_layout.itemAt(0).widget()
            layout_widget.remove_widget(widget)
            web_layout.takeAt(0)

        for widget in widgets:
            layout_widget.add_widget(widget)

    reacton.use_effect(add_children, children)
    # del kwargs["comp"]
    # del kwargs["kwargs"]
    layout = Element(comp, kwargs=kwargs)
    return layout


@reacton.component
def QContainer(**kwargs):
    layout = QContainerRaw(**kwargs)
    return layout
