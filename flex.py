from PySide6.QtWidgets import QLayout, QLayoutItem
from PySide6.QtCore import QRect, QSize, QPoint, Property

from stretchable import Node
from stretchable.style import *


def snake_to_camel(name):
    parts = name.split("_")
    name = parts[0] + "".join([k.title() for k in parts[1:]])
    return name


def snake_to_title(name):
    parts = name.split("_")
    name = "".join([k.title() for k in parts])
    return name


def snake_to_prop(name):
    parts = name.split("-")
    name = "_".join([k.upper() for k in parts])
    return name


def set_pyqtproperties(klass, properties, type):
    def make_get(prop):
        def property_(self):
            return getattr(klass, "_" + prop)

        setattr(klass, snake_to_camel("get_" + prop), property_)

    def make_set(prop):
        def property_(self, value):
            if type == int:
                setattr(klass, "_" + prop, value)

            if type == str:
                prop_enum = globals().get(snake_to_title(prop))
                if value == "":
                    value = prop_enum(0)
                    print("------------", value)
                val = getattr(prop_enum, snake_to_prop(value))
                setattr(klass, "_" + prop, val)

        setattr(klass, snake_to_camel("set_" + prop), property_)

    if isinstance(properties, str):
        properties = properties.split()

    for prop in properties:
        if type == int:
            setattr(klass, "_" + prop, 0)
        if type == str:
            prop_enum = globals().get(snake_to_title(prop))
            setattr(klass, "_" + prop, prop_enum[prop_enum(0).name])

        make_get(prop)
        make_set(prop)
        setattr(
            klass,
            prop,
            Property(
                type,
                snake_to_camel("get_" + prop),
                snake_to_camel("set_" + prop),
            ),
        )


def set_int_properties(properties):
    def decorator(klass):
        set_pyqtproperties(klass, properties, int)
        return klass

    return decorator


def set_str_properties(properties):
    def decorator(klass):
        set_pyqtproperties(klass, properties, str)
        return klass

    return decorator


flexbox_props = ["flex_direction", "justify_content", "align_items"]


@set_str_properties(" ".join(flexbox_props))
@set_int_properties("gap")
class FlexboxLayout(QLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._item_list = []
        self._root = None
        self._class_name = ""
        print(self._class_name, "INIT", self._flex_direction)

    def getClassName(self):
        return self._class_name

    def setClassName(self, value):
        self._class_name = value

    class_name = Property(str, getClassName, setClassName)

    def addItem(self, item: QLayoutItem):
        self._item_list.append(item)

    def count(self) -> int:
        return len(self._item_list)

    def itemAt(self, index: int) -> QLayoutItem:
        if 0 <= index < len(self._item_list):
            return self._item_list[index]
        return None

    def takeAt(self, index: int) -> QLayoutItem:
        if 0 <= index < len(self._item_list):
            return self._item_list.pop(index)
        return None

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        # height = self._do_layout(QRect(0, 0, width, 0), True)
        return self.minimumSize().height()

    def setGeometry(self, rect: QRect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self) -> QSize:
        grandParent = self.parentWidget().parentWidget()
        return QSize(grandParent.width(), self.minimumSize().height())

    def minimumSize(self) -> QSize:
        if self._root is None:
            self._root = self.flexNode()
            for item in self._item_list:
                self._root.add(
                    Node(
                        size=(
                            item.widget().sizeHint().width(),
                            item.widget().sizeHint().height(),
                        )
                    )
                )
            self._root.compute_layout()
            size = QSize()
            margins = self.contentsMargins()
            size += QSize(
                margins.left() + margins.right(),
                margins.top() + margins.bottom(),
            )
            return size
        else:
            box = self._root.get_box()
            return QSize(box.width, box.height)

    def _do_layout(self, rect: QRect, test_only: bool):
        print(self._class_name, self._flex_direction)
        self._root = self.flexNode(size=(rect.width(), rect.height()))
        for item in self._item_list:
            self._root.add(
                Node(
                    size=(
                        item.widget().sizeHint().width(),
                        item.widget().sizeHint().height(),
                    )
                )
            )
        self._root.compute_layout(available_space=(rect.width(), rect.height()))
        for i, item in enumerate(self._item_list):
            box = self._root.find(f"/{i}").get_box()
            item.widget().setGeometry(
                QRect(QPoint(box.x, box.y), QSize(box.width, box.height))
            )
        return self._root.get_box().height

    def flexNode(self, **kwargs):
        d = {"gap": self._gap}
        for prop in flexbox_props:
            d[prop] = getattr(self, "_" + prop)
        return Node(**kwargs, **d)
