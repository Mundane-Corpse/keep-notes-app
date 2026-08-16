import flet as ft
from typing import Callable, List
from models.note import Note, ChecklistItem
from .colors import get_card_bg_color, get_card_border_color, get_text_color
from .color_picker import ColorPickerRow


class NoteCard(ft.Container):
    def __init__(
        self,
        note: Note,
        on_click_note: Callable[[Note], None],
        on_toggle_pin: Callable[[Note], None],
        on_change_color: Callable[[Note, str], None],
        on_toggle_archive: Callable[[Note], None],
        on_trash_note: Callable[[Note], None],
        on_restore_note: Callable[[Note], None],
        on_delete_forever: Callable[[Note], None],
        on_toggle_checklist_item: Callable[[Note, str, bool], None],
        is_dark: bool = False,
        is_grid_view: bool = True
    ):
        self.note = note
        self.on_click_note = on_click_note
        self.on_toggle_pin = on_toggle_pin
        self.on_change_color = on_change_color
        self.on_toggle_archive = on_toggle_archive
        self.on_trash_note = on_trash_note
        self.on_restore_note = on_restore_note
        self.on_delete_forever = on_delete_forever
        self.on_toggle_checklist_item = on_toggle_checklist_item
        self.is_dark = is_dark
        self.is_grid_view = is_grid_view

        self.show_color_picker = False
        self.color_picker_container = ft.Container(visible=False, padding=ft.Padding.only(top=6, bottom=2))

        bg_color = get_card_bg_color(self.note.color, self.is_dark)
        border_color = get_card_border_color(self.note.color, self.is_dark)

        super().__init__(
            width=240 if self.is_grid_view else 600,
            border_radius=8,
            border=ft.Border.all(1, border_color),
            bgcolor=bg_color,
            padding=ft.Padding.all(12),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=3,
                color="#15000000" if not is_dark else "#30000000",
                offset=ft.Offset(0, 1)
            ),
            animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
            content=self._build_content()
        )

    def _toggle_color_picker_view(self, e):
        self.show_color_picker = not self.show_color_picker
        self.color_picker_container.visible = self.show_color_picker
        if self.show_color_picker:
            self.color_picker_container.content = ColorPickerRow(
                selected_color=self.note.color,
                on_color_selected=self._handle_color_change,
                is_dark=self.is_dark
            )
        self.update()

    def _handle_color_change(self, new_color: str):
        self.note.color = new_color
        self.show_color_picker = False
        self.color_picker_container.visible = False
        self.bgcolor = get_card_bg_color(new_color, self.is_dark)
        self.border = ft.Border.all(1, get_card_border_color(new_color, self.is_dark))
        self.on_change_color(self.note, new_color)
        self.update()

    def _build_content(self) -> ft.Column:
        text_color = get_text_color(self.note.color, self.is_dark)
        sub_text_color = "#9AA0A6" if self.is_dark else "#5F6368"

        # Card Header: Title + Pin button
        header_controls = []
        if self.note.title.strip():
            header_controls.append(
                ft.Text(
                    self.note.title,
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color=text_color,
                    expand=True
                )
            )
        else:
            header_controls.append(ft.Container(expand=True))

        if not self.note.is_trashed:
            header_controls.append(
                ft.IconButton(
                    icon=ft.Icons.PUSH_PIN if self.note.is_pinned else ft.Icons.PUSH_PIN_OUTLINED,
                    icon_color="#FBBC04" if self.note.is_pinned else sub_text_color,
                    icon_size=18,
                    tooltip="Unpin note" if self.note.is_pinned else "Pin note",
                    on_click=lambda e: self.on_toggle_pin(self.note)
                )
            )

        header_row = ft.Row(
            controls=header_controls,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.START
        )

        # Body: Content or Checklist
        body_controls = []
        if self.note.note_type == "text" and self.note.content.strip():
            body_controls.append(
                ft.Text(
                    self.note.content,
                    size=13.5,
                    color=text_color,
                    max_lines=12,
                    overflow=ft.TextOverflow.ELLIPSIS
                )
            )
        elif self.note.note_type == "checklist" and self.note.checklist_items:
            # Render checklist items
            visible_items = self.note.checklist_items[:8]
            for item in visible_items:
                def toggle_item(e, it=item):
                    self.on_toggle_checklist_item(self.note, it.id, e.control.value)

                item_row = ft.Row(
                    controls=[
                        ft.Checkbox(
                            value=item.completed,
                            on_change=toggle_item,
                            fill_color="#1A73E8",
                            check_color="#FFFFFF"
                        ),
                        ft.Text(
                            item.text,
                            size=13,
                            color=sub_text_color if item.completed else text_color,
                            style=ft.TextStyle(
                                decoration=ft.TextDecoration.LINE_THROUGH if item.completed else ft.TextDecoration.NONE
                            ),
                            expand=True,
                            overflow=ft.TextOverflow.ELLIPSIS
                        )
                    ],
                    spacing=2,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                )
                body_controls.append(item_row)

            if len(self.note.checklist_items) > 8:
                remaining = len(self.note.checklist_items) - 8
                body_controls.append(
                    ft.Text(
                        f"+ {remaining} more items",
                        size=12,
                        color=sub_text_color,
                        italic=True
                    )
                )

        body_container = ft.Container(
            content=ft.Column(controls=body_controls, spacing=4),
            padding=ft.Padding.only(top=4, bottom=6),
            on_click=lambda e: self.on_click_note(self.note)
        )

        # Label chips
        labels_chips = []
        if self.note.labels:
            for lbl in self.note.labels:
                chip = ft.Container(
                    content=ft.Text(lbl, size=11, color=sub_text_color),
                    padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                    border_radius=10,
                    border=ft.Border.all(0.8, "#5F6368" if self.is_dark else "#DADCE0"),
                    bgcolor="#303134" if self.is_dark else "#F1F3F4"
                )
                labels_chips.append(chip)

        labels_row = ft.Row(
            controls=labels_chips,
            wrap=True,
            spacing=4
        ) if labels_chips else ft.Container()

        # Action Toolbar at bottom of card
        if self.note.is_trashed:
            # In Trash: Restore & Delete Forever
            actions_row = ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.RESTORE_FROM_TRASH,
                        icon_size=18,
                        icon_color=sub_text_color,
                        tooltip="Restore note",
                        on_click=lambda e: self.on_restore_note(self.note)
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_FOREVER,
                        icon_size=18,
                        icon_color="#EA4335",
                        tooltip="Delete forever",
                        on_click=lambda e: self.on_delete_forever(self.note)
                    )
                ],
                alignment=ft.MainAxisAlignment.END,
                spacing=0
            )
        else:
            # Normal Note Actions
            actions_row = ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.PALETTE_OUTLINED,
                        icon_size=16,
                        icon_color=sub_text_color,
                        tooltip="Background options",
                        on_click=self._toggle_color_picker_view
                    ),
                    ft.IconButton(
                        icon=ft.Icons.UNARCHIVE_OUTLINED if self.note.is_archived else ft.Icons.ARCHIVE_OUTLINED,
                        icon_size=16,
                        icon_color=sub_text_color,
                        tooltip="Unarchive" if self.note.is_archived else "Archive",
                        on_click=lambda e: self.on_toggle_archive(self.note)
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_size=16,
                        icon_color=sub_text_color,
                        tooltip="Delete note",
                        on_click=lambda e: self.on_trash_note(self.note)
                    ),
                    ft.IconButton(
                        icon=ft.Icons.EDIT_OUTLINED,
                        icon_size=16,
                        icon_color=sub_text_color,
                        tooltip="Edit note",
                        on_click=lambda e: self.on_click_note(self.note)
                    )
                ],
                alignment=ft.MainAxisAlignment.START,
                spacing=0
            )

        return ft.Column(
            controls=[
                header_row,
                body_container,
                labels_row,
                self.color_picker_container,
                actions_row
            ],
            spacing=4,
            tight=True
        )
