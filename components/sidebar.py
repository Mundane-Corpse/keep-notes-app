import flet as ft
from typing import Callable, List, Optional


class KeepSidebar(ft.Container):
    def __init__(
        self,
        current_view: str,
        current_label: Optional[str],
        labels: List[str],
        on_view_change: Callable[[str, Optional[str]], None],
        on_edit_labels: Callable[[], None],
        is_dark: bool = False,
        is_collapsed: bool = False
    ):
        self.current_view = current_view
        self.current_label = current_label
        self.labels = labels
        self.on_view_change = on_view_change
        self.on_edit_labels = on_edit_labels
        self.is_dark = is_dark
        self.is_collapsed = is_collapsed

        super().__init__(
            width=70 if is_collapsed else 260,
            animate_size=ft.Animation(200, ft.AnimationCurve.EASE_IN_OUT),
            padding=ft.Padding.only(top=12, right=12, left=12, bottom=12),
            content=self._build_content()
        )

    def _create_nav_item(
        self,
        icon: str,
        title: str,
        view_name: str,
        label_name: Optional[str] = None
    ) -> ft.Container:
        is_selected = (
            (self.current_view == view_name and label_name is None and self.current_label is None) or
            (self.current_view == "label" and self.current_label == label_name and label_name is not None)
        )

        selected_bg = "#41331C" if self.is_dark else "#FEEFC3"
        hover_bg = "#303134" if self.is_dark else "#F1F3F4"
        text_color = "#E8EAED" if self.is_dark else "#202124"
        active_icon_color = "#FDD663" if self.is_dark else "#E37400"
        default_icon_color = "#9AA0A6" if self.is_dark else "#5F6368"

        def on_click(e):
            self.on_view_change(view_name, label_name)

        item_content = ft.Row(
            controls=[
                ft.Icon(
                    icon,
                    size=22,
                    color=active_icon_color if is_selected else default_icon_color
                ),
                *([] if self.is_collapsed else [
                    ft.Text(
                        title,
                        size=14,
                        weight=ft.FontWeight.W_600 if is_selected else ft.FontWeight.W_500,
                        color=text_color,
                        overflow=ft.TextOverflow.ELLIPSIS,
                        expand=True
                    )
                ])
            ],
            spacing=18 if not self.is_collapsed else 0,
            alignment=ft.MainAxisAlignment.START if not self.is_collapsed else ft.MainAxisAlignment.CENTER
        )

        return ft.Container(
            content=item_content,
            bgcolor=selected_bg if is_selected else ft.Colors.TRANSPARENT,
            border_radius=24,
            padding=ft.Padding.symmetric(vertical=10, horizontal=16) if not self.is_collapsed else ft.Padding.symmetric(vertical=10, horizontal=8),
            on_click=on_click,
            tooltip=title if self.is_collapsed else None,
            ink=True
        )

    def _build_content(self) -> ft.Column:
        items = [
            self._create_nav_item(ft.Icons.LIGHTBULB_OUTLINE, "Notes", "notes"),
            self._create_nav_item(ft.Icons.ARCHIVE_OUTLINED, "Archive", "archive"),
            self._create_nav_item(ft.Icons.DELETE_OUTLINE, "Trash", "trash"),
        ]

        # Labels section
        if not self.is_collapsed:
            items.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(
                                "LABELS",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color="#9AA0A6" if self.is_dark else "#5F6368",
                                style=ft.TextStyle(letter_spacing=0.8)
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                    padding=ft.Padding.only(left=16, top=16, bottom=6, right=12)
                )
            )

        for label in self.labels:
            items.append(
                self._create_nav_item(
                    ft.Icons.LABEL_OUTLINE,
                    label,
                    "label",
                    label_name=label
                )
            )

        # Edit labels action
        edit_label_content = ft.Row(
            controls=[
                ft.Icon(
                    ft.Icons.EDIT_OUTLINED,
                    size=22,
                    color="#9AA0A6" if self.is_dark else "#5F6368"
                ),
                *([] if self.is_collapsed else [
                    ft.Text(
                        "Edit labels",
                        size=14,
                        weight=ft.FontWeight.W_500,
                        color="#E8EAED" if self.is_dark else "#202124"
                    )
                ])
            ],
            spacing=18 if not self.is_collapsed else 0,
            alignment=ft.MainAxisAlignment.START if not self.is_collapsed else ft.MainAxisAlignment.CENTER
        )

        items.append(
            ft.Container(
                content=edit_label_content,
                border_radius=24,
                padding=ft.Padding.symmetric(vertical=10, horizontal=16) if not self.is_collapsed else ft.Padding.symmetric(vertical=10, horizontal=8),
                on_click=lambda e: self.on_edit_labels(),
                tooltip="Edit labels" if self.is_collapsed else None,
                ink=True
            )
        )

        return ft.Column(
            controls=items,
            spacing=4,
            scroll=ft.ScrollMode.AUTO,
            expand=True
        )
