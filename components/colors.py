from typing import Dict, Any, List

KEEP_PALETTES: Dict[str, Dict[str, str]] = {
    "default": {
        "name": "Default",
        "light_bg": "#FFFFFF",
        "dark_bg": "#202124",
        "light_border": "#E0E0E0",
        "dark_border": "#5F6368",
        "icon_hex": "#E8EAED"
    },
    "peach": {
        "name": "Peach",
        "light_bg": "#FA9D95",
        "dark_bg": "#5C2B29",
        "light_border": "#F28B82",
        "dark_border": "#773330",
        "icon_hex": "#F28B82"
    },
    "sand": {
        "name": "Sand",
        "light_bg": "#FCD074",
        "dark_bg": "#614A19",
        "light_border": "#FBBC04",
        "dark_border": "#7E6020",
        "icon_hex": "#FBBC04"
    },
    "yellow": {
        "name": "Yellow",
        "light_bg": "#FFF475",
        "dark_bg": "#635D19",
        "light_border": "#FFF04B",
        "dark_border": "#807720",
        "icon_hex": "#FFF475"
    },
    "mint": {
        "name": "Mint",
        "light_bg": "#CCFF90",
        "dark_bg": "#345920",
        "light_border": "#B9F675",
        "dark_border": "#45772B",
        "icon_hex": "#CCFF90"
    },
    "teal": {
        "name": "Teal",
        "light_bg": "#A7FFEB",
        "dark_bg": "#16504B",
        "light_border": "#80FBD7",
        "dark_border": "#1E6B65",
        "icon_hex": "#A7FFEB"
    },
    "fog": {
        "name": "Fog",
        "light_bg": "#CBF0F8",
        "dark_bg": "#2D555E",
        "light_border": "#AEE7F3",
        "dark_border": "#3A6E7A",
        "icon_hex": "#CBF0F8"
    },
    "storm": {
        "name": "Storm",
        "light_bg": "#AECBFA",
        "dark_bg": "#1E3A5F",
        "light_border": "#92B8F4",
        "dark_border": "#284D7E",
        "icon_hex": "#AECBFA"
    },
    "dusk": {
        "name": "Dusk",
        "light_bg": "#D7AEFB",
        "dark_bg": "#42275E",
        "light_border": "#C795F7",
        "dark_border": "#58347D",
        "icon_hex": "#D7AEFB"
    },
    "blossom": {
        "name": "Blossom",
        "light_bg": "#FDCFE8",
        "dark_bg": "#5B2245",
        "light_border": "#FBB4DD",
        "dark_border": "#782D5C",
        "icon_hex": "#FDCFE8"
    },
    "clay": {
        "name": "Clay",
        "light_bg": "#E6C9A8",
        "dark_bg": "#442F19",
        "light_border": "#D8B48A",
        "dark_border": "#5B3F22",
        "icon_hex": "#E6C9A8"
    }
}


def get_card_bg_color(color_key: str, is_dark: bool) -> str:
    palette = KEEP_PALETTES.get(color_key, KEEP_PALETTES["default"])
    return palette["dark_bg"] if is_dark else palette["light_bg"]


def get_card_border_color(color_key: str, is_dark: bool) -> str:
    palette = KEEP_PALETTES.get(color_key, KEEP_PALETTES["default"])
    return palette["dark_border"] if is_dark else palette["light_border"]


def get_text_color(color_key: str, is_dark: bool) -> str:
    if is_dark:
        return "#E8EAED"
    return "#202124"
