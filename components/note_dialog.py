import flet as ft
from datetime import datetime
from typing import Callable, List
from models.note import Note, ChecklistItem
from .colors import get_card_bg_color, get_card_border_color, get_text_color
from .color_picker import ColorPickerRow


class NoteEditDialog:
    def __init__(
        self,
        page: ft.Page,
        note: Note,
        available_labels: List[str],
        on_save_note: Callable[[Note], None],
        on_trash_note: Callable[[Note], None],
        is_dark: bool = False
    ):
        self.page = page
        self.note = note
        self.available_labels = available_labels
        self.on_save_note = on_save_note
        self.on_trash_note = on_trash_note
        self.is_dark = is_dark

        # Clone state for editing
        self.title_text = note.title
        self.content_text = note.content
        self.note_type = note.note_type
        self.color = note.color
        self.is_pinned = note.is_pinned
        self.labels = list(note.labels)
        self.checklist_items = [
            ChecklistItem(id=item.id, text=item.text, completed=item.completed)
            for item in note.checklist_items
        ]
        if self.note_type == "checklist" and not self.checklist_items:
            self.checklist_items = [ChecklistItem(text="", completed=False)]

        self.show_colors = False
        self.show_labels = False
        self._already_saved = False

        self.color_picker_container = ft.Container(visible=False, padding=ft.Padding.symmetric(vertical=4))
        self.labels_selector_container = ft.Container(visible=False, padding=ft.Padding.symmetric(vertical=4))

        self.title_input = ft.TextField(
            value=self.title_text,
            hint_text="Title",
            hint_style=ft.TextStyle(size=18, weight=ft.FontWeight.W_600, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=18, weight=ft.FontWeight.W_600, color=get_text_color(self.color, is_dark)),
            border=ft.InputBorder.NONE,
            dense=True,
            content_padding=ft.Padding.all(0),
            on_change=self._on_title_change,
            expand=True
        )

        self.content_input = ft.TextField(
            value=self.content_text,
            hint_text="Note",
            hint_style=ft.TextStyle(size=14, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=14, color=get_text_color(self.color, is_dark)),
            border=ft.InputBorder.NONE,
            multiline=True,
            min_lines=4,
            max_lines=18,
            dense=True,
            content_padding=ft.Padding.all(0),
            on_change=self._on_content_change,
            expand=True
        )

        self.dialog_content_column = ft.Column(
            controls=[],
            spacing=6,
            tight=True,
            scroll=ft.ScrollMode.AUTO
        )

        self.dialog_container = ft.Container(
            content=self.dialog_content_column,
            width=580,
            bgcolor=get_card_bg_color(self.color, self.is_dark),
            border_radius=12,
            padding=ft.Padding.all(16)
        )

        self.dialog = ft.AlertDialog(
            content=self.dialog_container,
            content_padding=ft.Padding.all(0),
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor=get_card_bg_color(self.color, self.is_dark),
            on_dismiss=lambda e: self._save_and_close(from_dismiss=True)
        )

        self._refresh_dialog_ui()

    def show(self):
        self.page.show_dialog(self.dialog)

    def _on_title_change(self, e):
        self.title_text = e.control.value

    def _on_content_change(self, e):
        self.content_text = e.control.value

    def _toggle_pin(self, e):
        self.is_pinned = not self.is_pinned
        self._refresh_dialog_ui()
        self.page.update()

    def _on_color_chosen(self, color_key: str):
        self.color = color_key
        self.dialog_container.bgcolor = get_card_bg_color(color_key, self.is_dark)
        self.dialog.bgcolor = get_card_bg_color(color_key, self.is_dark)
        text_c = get_text_color(color_key, self.is_dark)
        self.title_input.text_style.color = text_c
        self.content_input.text_style.color = text_c
        self._refresh_dialog_ui()
        self.page.update()

    def _toggle_mode(self, e):
        if self.note_type == "text":
            self.note_type = "checklist"
            lines = [l.strip() for l in (self.content_text or "").split("\n") if l.strip()]
            self.checklist_items = [ChecklistItem(text=l, completed=False) for l in lines]
            if not self.checklist_items:
                self.checklist_items = [ChecklistItem(text="", completed=False)]
        else:
            self.note_type = "text"
            text_lines = [i.text for i in self.checklist_items if i.text.strip()]
            self.content_text = "\n".join(text_lines)
            self.content_input.value = self.content_text

        self._refresh_dialog_ui()
        self.page.update()

    def _build_checklist_editor(self) -> ft.Column:
        items_controls = []
        for idx, item in enumerate(self.checklist_items):
            def on_check(e, it=item):
                it.completed = e.control.value
                self._refresh_dialog_ui()
                self.page.update()

            def on_txt(e, it=item):
                it.text = e.control.value

            def on_del(e, index=idx):
                if len(self.checklist_items) > 1:
                    self.checklist_items.pop(index)
                else:
                    self.checklist_items[0].text = ""
                self._refresh_dialog_ui()
                self.page.update()

            row = ft.Row(
                controls=[
                    ft.Checkbox(
                        value=item.completed,
                        on_change=on_check,
                        fill_color="#1A73E8",
                        check_color="#FFFFFF"
                    ),
                    ft.TextField(
                        value=item.text,
                        hint_text="List item",
                        hint_style=ft.TextStyle(size=14, color="#9AA0A6" if self.is_dark else "#5F6368"),
                        text_style=ft.TextStyle(
                            size=14,
                            color="#9AA0A6" if item.completed else get_text_color(self.color, self.is_dark),
                            decoration=ft.TextDecoration.LINE_THROUGH if item.completed else ft.TextDecoration.NONE
                        ),
                        border=ft.InputBorder.NONE,
                        dense=True,
                        content_padding=ft.Padding.symmetric(vertical=4),
                        on_change=on_txt,
                        expand=True
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        icon_size=16,
                        icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                        tooltip="Delete item",
                        on_click=on_del
                    )
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4
            )
            items_controls.append(row)

        def add_item(e):
            self.checklist_items.append(ChecklistItem(text="", completed=False))
            self._refresh_dialog_ui()
            self.page.update()

        add_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ADD, size=18, color="#9AA0A6" if self.is_dark else "#5F6368"),
                    ft.Text("List item", size=14, color="#9AA0A6" if self.is_dark else "#5F6368")
                ],
                spacing=8
            ),
            padding=ft.Padding.only(left=8, top=4, bottom=8),
            on_click=add_item,
            ink=True
        )
        items_controls.append(add_row)

        return ft.Column(controls=items_controls, spacing=2)

    def _build_labels_selector(self) -> ft.Row:
        chips = []
        for lbl in self.available_labels:
            is_sel = lbl in self.labels
            def toggle(e, l=lbl):
                if l in self.labels:
                    self.labels.remove(l)
                else:
                    self.labels.append(l)
                self._refresh_dialog_ui()
                self.page.update()

            chip = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.CHECK if is_sel else ft.Icons.LABEL_OUTLINE, size=14, color="#1A73E8" if is_sel else ("#E8EAED" if self.is_dark else "#5F6368")),
                        ft.Text(lbl, size=12, color="#1A73E8" if is_sel else ("#E8EAED" if self.is_dark else "#202124"))
                    ],
                    spacing=4
                ),
                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                border_radius=12,
                bgcolor="#D2E3FC" if (is_sel and not self.is_dark) else ("#1E3A5F" if is_sel else ("#303134" if self.is_dark else "#F1F3F4")),
                border=ft.Border.all(1, "#1A73E8" if is_sel else ("#5F6368" if self.is_dark else "#DADCE0")),
                on_click=toggle,
                ink=True
            )
            chips.append(chip)

        return ft.Row(
            controls=[
                ft.Text("Labels:", size=12, weight=ft.FontWeight.BOLD, color="#9AA0A6" if self.is_dark else "#5F6368"),
                *chips
            ],
            wrap=True,
            spacing=6
        )

    def _refresh_dialog_ui(self):
        sub_text_c = "#9AA0A6" if self.is_dark else "#5F6368"

        # Header
        header = ft.Row(
            controls=[
                self.title_input,
                ft.IconButton(
                    icon=ft.Icons.PUSH_PIN if self.is_pinned else ft.Icons.PUSH_PIN_OUTLINED,
                    icon_color="#FBBC04" if self.is_pinned else sub_text_c,
                    tooltip="Unpin note" if self.is_pinned else "Pin note",
                    on_click=self._toggle_pin
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        body = self.content_input if self.note_type == "text" else self._build_checklist_editor()

        # Update Color Picker Container
        if self.show_colors:
            self.color_picker_container.visible = True
            self.color_picker_container.content = ColorPickerRow(
                selected_color=self.color,
                on_color_selected=self._on_color_chosen,
                is_dark=self.is_dark
            )
        else:
            self.color_picker_container.visible = False

        # Update Labels Selector Container
        if self.show_labels:
            self.labels_selector_container.visible = True
            self.labels_selector_container.content = self._build_labels_selector()
        else:
            self.labels_selector_container.visible = False

        # Toolbar
        def toggle_colors(e):
            self.show_colors = not self.show_colors
            self._refresh_dialog_ui()
            self.page.update()

        def toggle_labels(e):
            self.show_labels = not self.show_labels
            self._refresh_dialog_ui()
            self.page.update()

        def delete_note(e):
            self.page.pop_dialog()
            self.on_trash_note(self.note)

        toolbar = ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.PALETTE_OUTLINED,
                            icon_color=sub_text_c,
                            tooltip="Background options",
                            icon_size=18,
                            on_click=toggle_colors
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CHECK_BOX_OUTLINED if self.note_type == "text" else ft.Icons.TEXT_SNIPPET_OUTLINED,
                            icon_color=sub_text_c,
                            tooltip="Switch to checkboxes" if self.note_type == "text" else "Switch to plain text",
                            icon_size=18,
                            on_click=self._toggle_mode
                        ),
                        ft.IconButton(
                            icon=ft.Icons.LABEL_OUTLINE,
                            icon_color=sub_text_c,
                            tooltip="Edit labels",
                            icon_size=18,
                            on_click=toggle_labels
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=sub_text_c,
                            tooltip="Delete note",
                            icon_size=18,
                            on_click=delete_note
                        )
                    ],
                    spacing=2
                ),
                ft.TextButton(
                    "Close",
                    style=ft.ButtonStyle(
                        color="#1A73E8",
                        text_style=ft.TextStyle(weight=ft.FontWeight.BOLD)
                    ),
                    on_click=lambda e: self._save_and_close()
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        self.dialog_content_column.controls = [
            header,
            ft.Container(content=body, padding=ft.Padding.symmetric(vertical=8)),
            self.color_picker_container,
            self.labels_selector_container,
            toolbar
        ]

    def _save_and_close(self, from_dismiss: bool = False):
        if self._already_saved:
            return
        self._already_saved = True

        if not from_dismiss:
            self.page.pop_dialog()

        # Update note instance
        self.note.title = (self.title_text or "").strip()
        self.note.color = self.color
        self.note.is_pinned = self.is_pinned
        self.note.labels = list(self.labels)
        self.note.note_type = self.note_type
        if self.note_type == "text":
            self.note.content = (self.content_text or "").strip()
        else:
            self.note.checklist_items = [i for i in self.checklist_items if i.text.strip()]
            self.note.content = ""
        self.note.updated_at = datetime.now().isoformat()

        self.on_save_note(self.note)
