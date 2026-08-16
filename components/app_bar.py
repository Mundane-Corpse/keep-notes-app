import flet as ft
from typing import Callable


class KeepAppBar(ft.Container):
    def __init__(
        self,
        on_toggle_sidebar: Callable[[], None],
        on_search: Callable[[str], None],
        on_toggle_view_mode: Callable[[], None],
        on_toggle_theme: Callable[[], None],
        on_show_about: Callable[[], None],
        is_grid_view: bool = True,
        is_dark: bool = False,
        search_query: str = ""
    ):
        self.on_toggle_sidebar = on_toggle_sidebar
        self.on_search = on_search
        self.on_toggle_view_mode = on_toggle_view_mode
        self.on_toggle_theme = on_toggle_theme
        self.on_show_about = on_show_about
        self.is_grid_view = is_grid_view
        self.is_dark = is_dark
        self.search_query = search_query

        # Search field
        self.search_input = ft.TextField(
            value=self.search_query,
            hint_text="Search notes, labels, or content...",
            hint_style=ft.TextStyle(size=14, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=14, color="#E8EAED" if is_dark else "#202124"),
            border=ft.InputBorder.NONE,
            dense=True,
            content_padding=ft.Padding.only(left=8, top=8, bottom=8, right=8),
            on_change=self._handle_search_change,
            expand=True
        )

        self.clear_button = ft.IconButton(
            icon=ft.Icons.CLOSE,
            icon_size=18,
            icon_color="#9AA0A6" if is_dark else "#5F6368",
            tooltip="Clear search",
            visible=bool(self.search_query),
            on_click=self._clear_search
        )

        super().__init__(
            height=68,
            padding=ft.Padding.symmetric(horizontal=16, vertical=8),
            border=ft.Border(
                bottom=ft.BorderSide(1, "#3C4043" if is_dark else "#E0E0E0")
            ),
            bgcolor="#202124" if is_dark else "#FFFFFF",
            content=self._build_content()
        )

    def _handle_search_change(self, e):
        self.search_query = self.search_input.value or ""
        new_vis = bool(self.search_query)
        if self.clear_button.visible != new_vis:
            self.clear_button.visible = new_vis
            if self.clear_button.page:
                self.clear_button.update()
        self.on_search(self.search_query)

    def _clear_search(self, e):
        self.search_input.value = ""
        self.search_query = ""
        self.clear_button.visible = False
        if self.search_input.page:
            self.search_input.update()
        if self.clear_button.page:
            self.clear_button.update()
        self.on_search("")

    def _build_content(self) -> ft.Row:
        # Left branding
        left_section = ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.MENU,
                    icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                    tooltip="Main menu",
                    on_click=lambda e: self.on_toggle_sidebar()
                ),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.LIGHTBULB_ROUNDED,
                                color="#FBBC04",
                                size=30
                            ),
                            ft.Text(
                                "Keep",
                                size=22,
                                weight=ft.FontWeight.W_600,
                                color="#E8EAED" if self.is_dark else "#5F6368"
                            )
                        ],
                        spacing=8
                    ),
                    padding=ft.Padding.only(left=4, right=12)
                )
            ],
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        # Center Search bar
        search_box = ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.SEARCH,
                        icon_size=20,
                        icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                        tooltip="Search"
                    ),
                    self.search_input,
                    self.clear_button
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER
            ),
            bgcolor="#303134" if self.is_dark else "#F1F3F4",
            border_radius=8,
            height=46,
            expand=True,
            padding=ft.Padding.symmetric(horizontal=6)
        )

        # Right actions
        right_section = ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.VIEW_AGENDA_OUTLINED if self.is_grid_view else ft.Icons.GRID_VIEW_OUTLINED,
                    icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                    tooltip="List view" if self.is_grid_view else "Grid view",
                    on_click=lambda e: self.on_toggle_view_mode()
                ),
                ft.IconButton(
                    icon=ft.Icons.LIGHT_MODE_OUTLINED if self.is_dark else ft.Icons.DARK_MODE_OUTLINED,
                    icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                    tooltip="Switch to light mode" if self.is_dark else "Switch to dark mode",
                    on_click=lambda e: self.on_toggle_theme()
                ),
                ft.IconButton(
                    icon=ft.Icons.INFO_OUTLINE,
                    icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                    tooltip="About Keep",
                    on_click=lambda e: self.on_show_about()
                )
            ],
            alignment=ft.MainAxisAlignment.END,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        return ft.Row(
            controls=[
                left_section,
                ft.Container(content=search_box, expand=True, padding=ft.Padding.symmetric(horizontal=12)),
                right_section
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )
