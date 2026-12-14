import sys
from PySide6.QtWidgets import QApplication, QLabel
from web_layout import Window, QContainer

from stretchable.style import Display, AUTO, Style, PCT, FlexDirection

if __name__ == "__main__":
    app = QApplication()
    window = Window(
        node_style={
            "display": Display.FLEX,
            "flex_direction": FlexDirection.COLUMN,
            "size": (100 * PCT, 100 * PCT),
        },
    )

    header = QContainer(
        styleSheet="background:yellowgreen",
        node_style={"size": (100 * PCT, 20 * PCT), "padding": 20},
    )
    window.add_widget(header)
    header.add_widget(QLabel(text="header"))

    main = QContainer(
        node_style={
            "display": Display.FLEX,
            "flex_grow": 1,
            "flex_shrink": 1,
            "flex_basis": 0,
        },
    )
    window.add_widget(main)

    article = QContainer(node_style={"flex_grow": 1, "flex_shrink": 1, "flex_basis": 0})
    article.add_widget(QLabel(text="article"))
    main.add_widget(article)

    aside = QContainer(
        styleSheet="background:beige",
        node_style={
            "flex_grow": 0,
            "flex_shrink": 0,
            "flex_basis": 100,
        },
    )
    aside.add_widget(QLabel(text="aside"))
    main.add_widget(aside)

    nav = QContainer(
        styleSheet="background:#D7E8D4",
        node_style={
            "flex_grow": 0,
            "flex_shrink": 0,
            "flex_basis": 100,
        },
    )
    nav.add_widget(QLabel(text="nav"))
    main.add_widget(nav)

    footer = QContainer(
        styleSheet="background:yellowgreen",
        node_style={"size": (100 * PCT, 20 * PCT), "padding": 20},
    )
    window.add_widget(footer)
    footer.add_widget(QLabel(text="footer"))

    window.show()

    # body = QContainer(frameStyle=1)
    # body.add_widget(QLabel(text="sdsd"))
    # div = QContainer(frameStyle=1)
    # body.show()
    sys.exit(app.exec())
