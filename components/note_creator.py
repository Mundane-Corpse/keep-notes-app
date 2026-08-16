import flet as ft
from typing import Callable, List, Optional
from models.note import Note, ChecklistItem
from .colors import get_card_bg_color, get_card_border_color, get_text_color
from .color_picker import ColorPickerRow


class NoteCreator(ft.Container):
    def __init__(
        self,
        on_create_note: Callable[[Note], None],
        available_labels: List[str],
        is_dark: bool = False
    ):
        self.on_create_note = on_create_note
        self.available_labels = available_labels
        self.is_dark = is_dark

        # Note creation state
        self.is_expanded = False
        self.note_type = "text"  # "text" or "checklist"
        self.color = "default"
        self.is_pinned = False
        self.selected_labels: List[str] = []
        self.checklist_items: List[ChecklistItem] = []

        # Form controls
        self.title_input = ft.TextField(
            hint_text="Title",
            hint_style=ft.TextStyle(size=16, weight=ft.FontWeight.W_600, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=16, weight=ft.FontWeight.W_600, color="#E8EAED" if is_dark else "#202124"),
            border=ft.InputBorder.NONE,
            dense=True,
            content_padding=ft.Padding.all(0),
            expand=True
        )

        self.content_input = ft.TextField(
            hint_text="Take a note...",
            hint_style=ft.TextStyle(size=14, color="#9AA0A6" if is_dark else "#5F6368"),
            text_style=ft.TextStyle(size=14, color="#E8EAED" if is_dark else "#202124"),
            border=ft.InputBorder.NONE,
            multiline=True,
            min_lines=2,
            max_lines=12,
            dense=True,
            content_padding=ft.Padding.all(0),
            expand=True
        )

        self.color_picker_container = ft.Container(visible=False, padding=ft.Padding.only(top=8, bottom=4))
        self.labels_selector_container = ft.Container(visible=False, padding=ft.Padding.only(top=8, bottom=4))

        super().__init__(
            width=600,
            border_radius=8,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=6,
                color="#20000000" if not is_dark else "#40000000",
                offset=ft.Offset(0, 2)
            ),
            animate=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=self._build_collapsed()
        )
        self._update_appearance()

    def _update_appearance(self):
        bg = get_card_bg_color(self.color, self.is_dark)
        border_c = get_card_border_color(self.color, self.is_dark)
        self.bgcolor = bg
        self.border = ft.Border.all(1, border_c)

    def _expand(self, start_with_checklist: bool = False):
        self.is_expanded = True
        self.note_type = "checklist" if start_with_checklist else "text"
        if start_with_checklist and not self.checklist_items:
            self.checklist_items = [ChecklistItem(text="", completed=False)]
        self.content = self._build_expanded()
        self._update_appearance()
        self.update()

    def _collapse_and_save(self, save: bool = True):
        title = self.title_input.value.strip() if self.title_input.value else ""
        content = self.content_input.value.strip() if self.content_input.value else ""
        valid_checklist = [i for i in self.checklist_items if i.text.strip()]

        has_data = bool(title or content or valid_checklist)

        if save and has_data:
            new_note = Note(
                title=title,
                content=content if self.note_type == "text" else "",
                note_type=self.note_type,
                checklist_items=valid_checklist if self.note_type == "checklist" else [],
                color=self.color,
                is_pinned=self.is_pinned,
                labels=list(self.selected_labels)
            )
            self.on_create_note(new_note)

        # Reset state
        self.is_expanded = False
        self.note_type = "text"
        self.color = "default"
        self.is_pinned = False
        self.selected_labels = []
        self.checklist_items = []
        self.title_input.value = ""
        self.content_input.value = ""
        self.color_picker_container.visible = False
        self.labels_selector_container.visible = False

        self.content = self._build_collapsed()
        self._update_appearance()
        self.update()

    def _toggle_pin(self, e):
        self.is_pinned = not self.is_pinned
        self.content = self._build_expanded()
        self.update()

    def _toggle_color_picker(self, e):
        self.color_picker_container.visible = not self.color_picker_container.visible
        if self.color_picker_container.visible:
            self.color_picker_container.content = ColorPickerRow(
                selected_color=self.color,
                on_color_selected=self._on_color_chosen,
                is_dark=self.is_dark
            )
        self.update()

    def _on_color_chosen(self, color_key: str):
        self.color = color_key
        self._update_appearance()
        self.color_picker_container.content = ColorPickerRow(
            selected_color=self.color,
            on_color_selected=self._on_color_chosen,
            is_dark=self.is_dark
        )
        self.update()

    def _toggle_labels_selector(self, e):
        self.labels_selector_container.visible = not self.labels_selector_container.visible
        if self.labels_selector_container.visible:
            self.labels_selector_container.content = self._build_labels_chips()
        self.update()

    def _build_labels_chips(self) -> ft.Row:
        chips = []
        for lbl in self.available_labels:
            is_sel = lbl in self.selected_labels
            def toggle_lbl(e, l=lbl):
                if l in self.selected_labels:
                    self.selected_labels.remove(l)
                else:
                    self.selected_labels.append(l)
                self.labels_selector_container.content = self._build_labels_chips()
                self.update()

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
                on_click=toggle_lbl,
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

    def _toggle_note_mode(self, e):
        if self.note_type == "text":
            self.note_type = "checklist"
            content_text = self.content_input.value or ""
            lines = [l.strip() for l in content_text.split("\n") if l.strip()]
            self.checklist_items = [ChecklistItem(text=l, completed=False) for l in lines]
            if not self.checklist_items:
                self.checklist_items = [ChecklistItem(text="", completed=False)]
        else:
            self.note_type = "text"
            text_lines = [i.text for i in self.checklist_items if i.text.strip()]
            self.content_input.value = "\n".join(text_lines)
            self.checklist_items = []

        self.content = self._build_expanded()
        self.update()

    def _build_checklist_editor(self) -> ft.Column:
        items_controls = []
        for idx, item in enumerate(self.checklist_items):
            def on_check_changed(e, it=item):
                it.completed = e.control.value
                self.update()

            def on_text_changed(e, it=item):
                it.text = e.control.value

            def on_remove_item(e, index=idx):
                if len(self.checklist_items) > 1:
                    self.checklist_items.pop(index)
                else:
                    self.checklist_items[0].text = ""
                self.content = self._build_expanded()
                self.update()

            row = ft.Row(
                controls=[
                    ft.Checkbox(
                        value=item.completed,
                        on_change=on_check_changed,
                        fill_color="#1A73E8",
                        check_color="#FFFFFF"
                    ),
                    ft.TextField(
                        value=item.text,
                        hint_text="List item",
                        hint_style=ft.TextStyle(size=14, color="#9AA0A6" if self.is_dark else "#5F6368"),
                        text_style=ft.TextStyle(
                            size=14,
                            color="#9AA0A6" if item.completed else ("#E8EAED" if self.is_dark else "#202124"),
                            decoration=ft.TextDecoration.LINE_THROUGH if item.completed else ft.TextDecoration.NONE
                        ),
                        border=ft.InputBorder.NONE,
                        dense=True,
                        content_padding=ft.Padding.symmetric(vertical=4),
                        on_change=on_text_changed,
                        expand=True
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        icon_size=16,
                        icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                        tooltip="Delete item",
                        on_click=on_remove_item
                    )
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4
            )
            items_controls.append(row)

        def add_new_item(e):
            self.checklist_items.append(ChecklistItem(text="", completed=False))
            self.content = self._build_expanded()
            self.update()

        add_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ADD, size=18, color="#9AA0A6" if self.is_dark else "#5F6368"),
                    ft.Text("List item", size=14, color="#9AA0A6" if self.is_dark else "#5F6368")
                ],
                spacing=8
            ),
            padding=ft.Padding.only(left=8, top=4, bottom=8),
            on_click=add_new_item,
            ink=True
        )
        items_controls.append(add_row)

        return ft.Column(controls=items_controls, spacing=2)

    def _build_collapsed(self) -> ft.Container:
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(
                            "Take a note...",
                            size=14,
                            weight=ft.FontWeight.W_500,
                            color="#9AA0A6" if self.is_dark else "#5F6368"
                        ),
                        expand=True,
                        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                        on_click=lambda e: self._expand(start_with_checklist=False)
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CHECK_BOX_OUTLINED,
                        icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                        tooltip="New list",
                        on_click=lambda e: self._expand(start_with_checklist=True)
                    )
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER
            ),
            padding=ft.Padding.symmetric(horizontal=4, vertical=2)
        )

    def _build_expanded(self) -> ft.Container:
        # Header: Title + Pin button
        header = ft.Row(
            controls=[
                self.title_input,
                ft.IconButton(
                    icon=ft.Icons.PUSH_PIN if self.is_pinned else ft.Icons.PUSH_PIN_OUTLINED,
                    icon_color="#FBBC04" if self.is_pinned else ("#9AA0A6" if self.is_dark else "#5F6368"),
                    tooltip="Unpin note" if self.is_pinned else "Pin note",
                    on_click=self._toggle_pin
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        # Body: text input or checklist editor
        body = self.content_input if self.note_type == "text" else self._build_checklist_editor()

        # Bottom toolbar: Color, Checklist/Text toggle, Labels, Close button
        toolbar = ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.PALETTE_OUTLINED,
                            icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                            tooltip="Background options",
                            icon_size=18,
                            on_click=self._toggle_color_picker
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CHECK_BOX_OUTLINED if self.note_type == "text" else ft.Icons.TEXT_SNIPPET_OUTLINED,
                            icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                            tooltip="Switch to checkboxes" if self.note_type == "text" else "Switch to plain text",
                            icon_size=18,
                            on_click=self._toggle_note_mode
                        ),
                        ft.IconButton(
                            icon=ft.Icons.LABEL_OUTLINE,
                            icon_color="#9AA0A6" if self.is_dark else "#5F6368",
                            tooltip="Add label",
                            icon_size=18,
                            on_click=self._toggle_labels_selector
                        ),
                    ],
                    spacing=0
                ),
                ft.Row(
                    controls=[
                        ft.TextButton(
                            "Cancel",
                            style=ft.ButtonStyle(color="#9AA0A6" if self.is_dark else "#5F6368"),
                            on_click=lambda e: self._collapse_and_save(save=False)
                        ),
                        ft.TextButton(
                            "Close",
                            style=ft.ButtonStyle(
                                color="#1A73E8",
                                text_style=ft.TextStyle(weight=ft.FontWeight.BOLD)
                            ),
                            on_click=lambda e: self._collapse_and_save(save=True)
                        )
                    ],
                    spacing=4
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header,
                    ft.Container(content=body, padding=ft.Padding.symmetric(vertical=8)),
                    self.color_picker_container,
                    self.labels_selector_container,
                    toolbar
                ],
                spacing=4,
                tight=True
            ),
            padding=ft.Padding.all(12)
        )
