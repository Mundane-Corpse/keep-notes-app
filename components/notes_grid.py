import flet as ft
from typing import Callable, List, Optional
from models.note import Note
from .note_card import NoteCard


class NotesGrid(ft.Container):
    def __init__(
        self,
        notes: List[Note],
        current_view: str,
        current_label: Optional[str],
        search_query: str,
        on_click_note: Callable[[Note], None],
        on_toggle_pin: Callable[[Note], None],
        on_change_color: Callable[[Note, str], None],
        on_toggle_archive: Callable[[Note], None],
        on_trash_note: Callable[[Note], None],
        on_restore_note: Callable[[Note], None],
        on_delete_forever: Callable[[Note], None],
        on_empty_trash: Callable[[], None],
        on_toggle_checklist_item: Callable[[Note, str, bool], None],
        is_dark: bool = False,
        is_grid_view: bool = True
    ):
        self.notes = notes
        self.current_view = current_view
        self.current_label = current_label
        self.search_query = search_query
        self.on_click_note = on_click_note
        self.on_toggle_pin = on_toggle_pin
        self.on_change_color = on_change_color
        self.on_toggle_archive = on_toggle_archive
        self.on_trash_note = on_trash_note
        self.on_restore_note = on_restore_note
        self.on_delete_forever = on_delete_forever
        self.on_empty_trash = on_empty_trash
        self.on_toggle_checklist_item = on_toggle_checklist_item
        self.is_dark = is_dark
        self.is_grid_view = is_grid_view

        super().__init__(
            expand=True,
            padding=ft.Padding.only(left=24, right=24, top=16, bottom=32),
            content=self._build_content()
        )

    def _filter_notes(self) -> List[Note]:
        filtered = []
        for n in self.notes:
            # View filter
            if self.current_view == "trash":
                if not n.is_trashed:
                    continue
            elif self.current_view == "archive":
                if n.is_trashed or not n.is_archived:
                    continue
            elif self.current_view == "label":
                if n.is_trashed or n.is_archived or (self.current_label not in n.labels):
                    continue
            else:  # "notes" view
                if n.is_trashed or n.is_archived:
                    continue

            # Search query filter
            if self.search_query.strip():
                q = self.search_query.lower().strip()
                matches_title = q in n.title.lower()
                matches_content = q in n.content.lower()
                matches_checklist = any(q in item.text.lower() for item in n.checklist_items)
                matches_label = any(q in lbl.lower() for lbl in n.labels)
                if not (matches_title or matches_content or matches_checklist or matches_label):
                    continue

            filtered.append(n)
        return filtered

    def _build_card(self, note: Note) -> NoteCard:
        return NoteCard(
            note=note,
            on_click_note=self.on_click_note,
            on_toggle_pin=self.on_toggle_pin,
            on_change_color=self.on_change_color,
            on_toggle_archive=self.on_toggle_archive,
            on_trash_note=self.on_trash_note,
            on_restore_note=self.on_restore_note,
            on_delete_forever=self.on_delete_forever,
            on_toggle_checklist_item=self.on_toggle_checklist_item,
            is_dark=self.is_dark,
            is_grid_view=self.is_grid_view
        )

    def _build_empty_state(self) -> ft.Container:
        sub_color = "#9AA0A6" if self.is_dark else "#5F6368"

        if self.search_query.strip():
            icon = ft.Icons.SEARCH_OFF
            title = "No matching notes found"
            subtitle = f"No results for '{self.search_query}'"
        elif self.current_view == "trash":
            icon = ft.Icons.DELETE_OUTLINE
            title = "No notes in Trash"
            subtitle = "Deleted notes appear here"
        elif self.current_view == "archive":
            icon = ft.Icons.ARCHIVE_OUTLINED
            title = "No archived notes"
            subtitle = "Notes you archive appear here"
        elif self.current_view == "label":
            icon = ft.Icons.LABEL_OUTLINE
            title = f"No notes with label '{self.current_label}'"
            subtitle = "Tag notes with this label to find them here"
        else:
            icon = ft.Icons.LIGHTBULB_OUTLINE
            title = "Notes you add appear here"
            subtitle = "Create notes, checklists, and organize ideas"

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(icon, size=80, color=sub_color),
                    ft.Text(title, size=18, weight=ft.FontWeight.W_500, color=sub_color),
                    ft.Text(subtitle, size=13, color=sub_color)
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8
            ),
            alignment=ft.Alignment.CENTER,
            padding=ft.Padding.only(top=60, bottom=60)
        )

    def _build_content(self) -> ft.Column:
        display_notes = self._filter_notes()

        if not display_notes:
            return ft.Column(
                controls=[self._build_empty_state()],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                expand=True
            )

        content_elements = []

        # Trash header banner with Empty Trash button
        if self.current_view == "trash":
            trash_banner = ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Text(
                            "Notes in Trash are kept locally until emptied.",
                            size=13,
                            color="#9AA0A6" if self.is_dark else "#5F6368"
                        ),
                        ft.TextButton(
                            "Empty Trash",
                            style=ft.ButtonStyle(color="#1A73E8"),
                            on_click=lambda e: self.on_empty_trash()
                        )
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=16
                ),
                padding=ft.Padding.symmetric(vertical=8)
            )
            content_elements.append(trash_banner)

        # Check for pinned vs unpinned in notes/label view
        pinned_notes = [n for n in display_notes if n.is_pinned] if self.current_view not in ["trash", "archive"] else []
        unpinned_notes = [n for n in display_notes if not n.is_pinned] if self.current_view not in ["trash", "archive"] else display_notes

        def build_card_layout(note_list: List[Note]):
            cards = [self._build_card(n) for n in note_list]
            if self.is_grid_view:
                return ft.Row(
                    controls=cards,
                    wrap=True,
                    spacing=16,
                    run_spacing=16,
                    alignment=ft.MainAxisAlignment.START
                )
            else:
                return ft.Column(
                    controls=cards,
                    spacing=16,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )

        if pinned_notes:
            # Pinned Header
            content_elements.append(
                ft.Container(
                    content=ft.Text(
                        "PINNED",
                        size=11,
                        weight=ft.FontWeight.BOLD,
                        color="#9AA0A6" if self.is_dark else "#5F6368",
                        style=ft.TextStyle(letter_spacing=0.8)
                    ),
                    padding=ft.Padding.only(left=4, bottom=8, top=4)
                )
            )
            content_elements.append(build_card_layout(pinned_notes))

            if unpinned_notes:
                content_elements.append(
                    ft.Container(
                        content=ft.Text(
                            "OTHERS",
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color="#9AA0A6" if self.is_dark else "#5F6368",
                            style=ft.TextStyle(letter_spacing=0.8)
                        ),
                        padding=ft.Padding.only(left=4, bottom=8, top=24)
                    )
                )
                content_elements.append(build_card_layout(unpinned_notes))
        else:
            content_elements.append(build_card_layout(unpinned_notes))

        return ft.Column(
            controls=content_elements,
            spacing=8,
            scroll=ft.ScrollMode.AUTO,
            expand=True
        )
