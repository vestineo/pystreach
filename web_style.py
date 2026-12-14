NODE_STYLE_KEYS = [
    "display",
    "box_sizing",
    "overflow_x",
    "overflow_y",
    "scrollbar_width",
    "position",
    "inset",
    "gap",
    "margin",
    "border",
    "padding",
    "size",
    "min_size",
    "max_size",
    "flex_wrap",
    "flex_direction",
    "flex_grow",
    "flex_shrink",
    "flex_basis",
    "grid_template_rows",
    "grid_template_columns",
    "grid_auto_rows",
    "grid_auto_columns",
    "grid_auto_flow",
    "grid_row",
    "grid_column",
    "aspect_ratio",
    "align_items",
    "justify_items",
    "align_self",
    "justify_self",
    "align_content",
    "justify_content",
]


def separate_styles(style):
    """
    Separates a single style dictionary into node_style and visual_style dictionaries.

    Parameters:
    style (dict): Dictionary containing all style properties.

    Returns:
    tuple: (node_style, visual_style) dictionaries.
    """
    node_style = {}
    visual_style = {}

    for key, value in style.items():
        # Determine if the key belongs to node_style or visual_style
        if key in NODE_STYLE_KEYS:
            node_style[key] = value
        else:
            visual_style[key] = value

    return dict_to_css(node_style), dict_to_css(visual_style)


def dict_to_css(style_dict):
    """
    Converts a dictionary of CSS properties to a CSS string.

    Parameters:
    style_dict (dict): Dictionary where keys are CSS property names and values are the property values.

    Returns:
    str: A string representing the CSS properties in "property: value;" format.
    """
    css_lines = []
    for key, value in style_dict.items():
        css_key = key.replace("_", "-")  # Convert to kebab-case
        if isinstance(value, dict):
            # If value is a dict (e.g., inset), convert nested properties
            for sub_key, sub_value in value.items():
                sub_css_key = f"{css_key}-{sub_key}".replace("_", "-")
                css_lines.append(f"{sub_css_key}: {sub_value};")
        elif isinstance(value, list):
            css_lines.append(f"{css_key}: {' '.join(str(v) for v in value)};")
        else:
            css_lines.append(f"{css_key}: {value};")
    return " ".join(css_lines)
