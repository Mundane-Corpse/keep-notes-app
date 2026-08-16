import flet as ft
from typing import Callable, List


class LabelManagerDialog:
    def __init__(
        self,
        page: ft.Page,
        labels: List[str],
        on_add_label: Callable[[str], None],
        on_rename_label: Callable[[str, str], None],
        on_delete_label: Callable[[str], None],
        is_dark: bool = False
    ):
        self.page = page
        self.labels = list(labels)
        self.on_add_label = on_add_label
        self.on_rename_label = on_rename_label
        self.on_delete_label = on_delete_label
        self.is_dark = is_dark

        self.new_label_input = ft.TextField(
            hint_text="Create new label",
            hint_style=ft.TextStyle(size=14, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=14, color="#E8EAED" if is_dark else "#202124"),
            border=ft.InputBorder.NONE,
            dense=True,
            content_padding=ft.Padding.symmetric(vertical=4),
            expand=True
        )

        self.labels_list_column = ft.Column(
            controls=[],
            spacing=4,
            scroll=ft.ScrollMode.AUTO,
            height=300
        )

        self.dialog = ft.AlertDialog(
            title=ft.Text(
                "Edit labels",
                size=16,
                weight=ft.FontWeight.W_600,
                color="#E8EAED" if is_dark else "#202124"
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        # Create label row
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    ft.Icon(ft.Icons.ADD, size=20, color="#9AA0A6" if is_dark else "#5F6368"),
                                    self.new_label_input,
                                    ft.IconButton(
                                        icon=ft.Icons.CHECK,
                                        icon_size=20,
                                        icon_color="#1A73E8",
                                        tooltip="Create label",
                                        on_click=self._handle_add_label
                                    )
                                ],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER
                            ),
                            border=ft.Border(
                                bottom=ft.BorderSide(1, "#3C4043" if is_dark else "#E0E0E0")
                            ),
                            padding=ft.Padding.only(bottom=8)
                        ),
                        # Existing labels list
                        self.labels_list_column
                    ],
                    spacing=8,
                    tight=True
                ),
                width=340
            ),
            actions=[
                ft.TextButton(
                    "Done",
                    style=ft.ButtonStyle(
                        color="#1A73E8",
                        text_style=ft.TextStyle(weight=ft.FontWeight.BOLD)
                    ),
                    on_click=lambda e: self._close()
                )
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor="#303134" if is_dark else "#FFFFFF"
        )

        self._refresh_list()

    def show(self):
        self.page.show_dialog(self.dialog)

    def _close(self):
        self.page.pop_dialog()

    def _handle_add_label(self, e):
        name = (self.new_label_input.value or "").strip()
        if name and name not in self.labels:
            self.labels.append(name)
            self.new_label_input.value = ""
            self.on_add_label(name)
            self._refresh_list()
            self.page.update()

    def _handle_delete(self, label_name: str):
        if label_name in self.labels:
            self.labels.remove(label_name)
            self.on_delete_label(label_name)
            self._refresh_list()
            self.page.update()

    def _handle_rename(self, old_name: str, new_name: str):
        new_name = new_name.strip()
        if new_name and new_name != old_name:
            idx = self.labels.index(old_name)
            self.labels[idx] = new_name
            self.on_rename_label(old_name, new_name)
            self._refresh_list()
            self.page.update()

    def _refresh_list(self):
        rows = []
        sub_c = "#9AA0A6" if self.is_dark else "#5F6368"
        text_c = "#E8EAED" if self.is_dark else "#202124"

        for lbl in self.labels:
            name_field = ft.TextField(
                value=lbl,
                border=ft.InputBorder.NONE,
                dense=True,
                text_style=ft.TextStyle(size=14, color=text_c),
                content_padding=ft.Padding.symmetric(vertical=4),
                expand=True
            )

            def make_rename_handler(old=lbl, field=name_field):
                return lambda e: self._handle_rename(old, field.value)

            name_field.on_submit = make_rename_handler()

            row = ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_size=18,
                        icon_color=sub_c,
                        tooltip=f"Delete label '{lbl}'",
                        on_click=lambda e, l=lbl: self._handle_delete(l)
                    ),
                    name_field,
                    ft.IconButton(
                        icon=ft.Icons.CHECK,
                        icon_size=18,
                        icon_color="#1A73E8",
                        tooltip="Save rename",
                        on_click=make_rename_handler()
                    )
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2
            )
            rows.append(row)

        self.labels_list_column.controls = rows
