from PySide6.QtCore import QPoint, QRect, QSize, Property
from PySide6.QtWidgets import (
    QFrame,
    QLayout,
    QLayoutItem,
    QWidget,
)
from stretchable import Node
from stretchable.style import Display, AUTO, Style, PCT
from stretchable.style.geometry.size import (
    SizePointsPercentAuto,
    SizePoints,
)


class WebLayout(QLayout):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._item_list = []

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
        return False

    def heightForWidth(self, width: int) -> int:
        # height = self._do_layout(QRect(0, 0, width, 0), True)
        return self.minimumSize().height()

    def setGeometry(self, rect: QRect):
        super().setGeometry(rect)
        self._do_layout(rect)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    # TODO miminum size of window and container can be different
    # don't use compute on is_dirty we need that for layout changes
    def minimumSize(self) -> QSize:
        node: Node = self.parent().node
        if node.is_dirty and node.is_root:
            node.compute_layout()
        box = node.get_box()
        return QSize(box.width, box.height)

    def _do_layout(self, size: QRect):
        root: Node = self.parent().node

        if root.is_dirty and not root.is_root:
            return None

        # if root.is_root:
        root.compute_layout(available_space=(size.width(), size.height()))

        for child, child_node in zip(self._item_list, root):
            child = child.widget()
            # self.restyle(child)
            box = child_node.get_box()
            width = int(box.width)
            height = int(box.height)
            child.setGeometry(QRect(QPoint(box.x, box.y), QSize(width, height)))

        root_size = root.get_box()
        return int(root_size.height)

    @staticmethod
    def restyle(widget):
        if hasattr(widget, "node_style"):
            try:
                widget.node.style = Style(**widget.node_style)
            except Exception as e:
                print(e)


class QContainer(QFrame):
    def __init__(self, *args, node_style: str = "", **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(WebLayout())

        self.default_style = "display: block; width: 100; height: auto;"
        self.node_style = self.default_style + node_style
        self.node = Node()
        self.node.style = Style.from_inline(node_style)

    def setNodeStyle(self, node_style):
        new_style = self.default_style + node_style
        if new_style != self.node_style:
            try:
                self.node.style = Style.from_inline(new_style)
            except Exception as e:
                print(e)

    def add_widget(self, widget):
        self.layout().addWidget(widget)
        widget.changeEvent = self.modchangeEvent(widget)
        ## TODO change setting node style here, it will work on initally only
        if not hasattr(widget, "node"):
            widget.node = Node(measure=self.measure_function(widget))

        self.node.add(widget.node)

    def remove_widget(self, widget):
        self.node.remove(widget.node)

    def measure_function(self, widget):
        def measure(n, s, av):
            return SizePoints(
                width=widget.sizeHint().width(),
                height=widget.sizeHint().height(),
            )

        return measure

    def modchangeEvent(self, widget):
        oldchangeevent = widget.changeEvent

        def changeevent(event):
            if hasattr(widget, "node"):
                widget.node.mark_dirty()
            return oldchangeevent(event)

        return changeevent


class Window(QWidget):
    def __init__(self, *args, node_style={}, **kwargs):
        super().__init__(*args, **kwargs)
        self.default_style = {
            "display": Display.BLOCK,
            "size": SizePointsPercentAuto(width=AUTO, height=AUTO),
        }
        self.node_style = self.default_style
        self.node_style.update(node_style)
        self.node = Node(**self.node_style)
        self.setLayout(WebLayout())

    def setNodeStyle(self, node_style):
        self.node_style = self.default_style
        self.node_style.update(node_style)

    def add_widget(self, widget):
        self.layout().addWidget(widget)

        if not hasattr(widget, "node"):
            widget.node = Node(
                size=(widget.sizeHint().width(), widget.sizeHint().height()),
            )
        self.node.add(widget.node)

    def remove_widget(self, widget):
        self.node.remove(widget.node)

    def show(self):
        self.node.compute_layout()
        box = self.node.get_box()
        self.resize(QSize(box.width, box.height))
        return super().show()
