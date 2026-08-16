import flet as ft
from typing import Callable
from .colors import KEEP_PALETTES


class ColorPickerRow(ft.Row):
    def __init__(self, selected_color: str, on_color_selected: Callable[[str], None], is_dark: bool = False):
        self.selected_color = selected_color
        self.on_color_selected = on_color_selected
        self.is_dark = is_dark
        
        swatches = []
        for key, info in KEEP_PALETTES.items():
            is_active = (key == self.selected_color)
            bg = info["icon_hex"]
            border = ft.Border.all(2.5, "#1A73E8" if is_active else ("#757575" if key == "default" else "#BDBDBD"))
            
            btn = ft.Container(
                content=ft.Icon(
                    ft.Icons.CHECK, 
                    size=14, 
                    color="#1A73E8" if is_active else ft.Colors.TRANSPARENT
                ) if is_active else None,
                width=26,
                height=26,
                border_radius=13,
                bgcolor=bg,
                border=border,
                tooltip=info["name"],
                alignment=ft.Alignment.CENTER,
                on_click=lambda e, k=key: self._handle_click(k),
                animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
                ink=True
            )
            swatches.append(btn)
            
        super().__init__(
            controls=swatches,
            spacing=6,
            wrap=True,
            alignment=ft.MainAxisAlignment.START
        )

    def _handle_click(self, color_key: str):
        self.selected_color = color_key
        if self.on_color_selected:
            self.on_color_selected(color_key)
