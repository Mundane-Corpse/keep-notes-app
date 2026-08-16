import flet as ft
import sys
from typing import Optional

from models.note import Note, ChecklistItem
from storage.db import NotesDB
from components import (
    KeepAppBar,
    KeepSidebar,
    NoteCreator,
    NotesGrid,
    NoteEditDialog,
    LabelManagerDialog
)


def main(page: ft.Page):
    page.title = "Google Keep - Notes and Lists"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.spacing = 0

    # Initialize Database
    db = NotesDB()
    notes, labels = db.load_all()

    # Application State
    state = {
        "notes": notes,
        "labels": labels,
        "current_view": "notes",  # "notes" | "archive" | "trash" | "label"
        "current_label": None,
        "search_query": "",
        "is_grid_view": True,
        "is_dark": False,
        "is_sidebar_collapsed": False
    }

    def save_state():
        db.save_all(state["notes"], state["labels"])

    # UI Containers
    app_bar_holder = ft.Container()
    sidebar_holder = ft.Container()
    main_content_holder = ft.Column(expand=True, spacing=0)

    def update_canvas():
        is_dark = state["is_dark"]
        canvas_controls = []

        # In "notes" view, show top Note Creator bar
        if state["current_view"] == "notes" and not state["search_query"]:
            creator_widget = ft.Container(
                content=NoteCreator(
                    on_create_note=handle_create_note,
                    available_labels=state["labels"],
                    is_dark=is_dark
                ),
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding.only(top=24, bottom=16)
            )
            canvas_controls.append(creator_widget)

        # Notes Grid / Canvas
        grid_widget = NotesGrid(
            notes=state["notes"],
            current_view=state["current_view"],
            current_label=state["current_label"],
            search_query=state["search_query"],
            on_click_note=handle_open_note_dialog,
            on_toggle_pin=handle_toggle_pin,
            on_change_color=handle_change_color,
            on_toggle_archive=handle_toggle_archive,
            on_trash_note=handle_trash_note,
            on_restore_note=handle_restore_note,
            on_delete_forever=handle_delete_forever,
            on_empty_trash=handle_empty_trash,
            on_toggle_checklist_item=handle_toggle_checklist_item,
            is_dark=is_dark,
            is_grid_view=state["is_grid_view"]
        )
        canvas_controls.append(grid_widget)

        main_content_holder.controls = canvas_controls
        if main_content_holder.page:
            main_content_holder.update()

    def refresh_ui(rebuild_app_bar: bool = True):
        is_dark = state["is_dark"]
        page.theme_mode = ft.ThemeMode.DARK if is_dark else ft.ThemeMode.LIGHT
        page.bgcolor = "#202124" if is_dark else "#FFFFFF"

        # 1. Update App Bar
        if rebuild_app_bar or app_bar_holder.content is None:
            app_bar_holder.content = KeepAppBar(
                on_toggle_sidebar=handle_toggle_sidebar,
                on_search=handle_search,
                on_toggle_view_mode=handle_toggle_view_mode,
                on_toggle_theme=handle_toggle_theme,
                on_show_about=handle_show_about,
                is_grid_view=state["is_grid_view"],
                is_dark=is_dark,
                search_query=state["search_query"]
            )
            if app_bar_holder.page:
                app_bar_holder.update()

        # 2. Update Sidebar
        sidebar_holder.content = KeepSidebar(
            current_view=state["current_view"],
            current_label=state["current_label"],
            labels=state["labels"],
            on_view_change=handle_view_change,
            on_edit_labels=handle_open_label_dialog,
            is_dark=is_dark,
            is_collapsed=state["is_sidebar_collapsed"]
        )
        if sidebar_holder.page:
            sidebar_holder.update()

        # 3. Build Main Canvas
        update_canvas()
        page.update()

    # Handlers
    def handle_create_note(new_note: Note):
        state["notes"].insert(0, new_note)
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_save_note(updated_note: Note):
        for idx, n in enumerate(state["notes"]):
            if n.id == updated_note.id:
                state["notes"][idx] = updated_note
                break
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_toggle_pin(note: Note):
        note.is_pinned = not note.is_pinned
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_change_color(note: Note, new_color: str):
        note.color = new_color
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_toggle_archive(note: Note):
        note.is_archived = not note.is_archived
        if note.is_archived:
            note.is_pinned = False
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_trash_note(note: Note):
        note.is_trashed = True
        note.is_pinned = False
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_restore_note(note: Note):
        note.is_trashed = False
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_delete_forever(note: Note):
        state["notes"] = [n for n in state["notes"] if n.id != note.id]
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_empty_trash():
        state["notes"] = [n for n in state["notes"] if not n.is_trashed]
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_toggle_checklist_item(note: Note, item_id: str, completed: bool):
        for item in note.checklist_items:
            if item.id == item_id:
                item.completed = completed
                break
        save_state()
        refresh_ui(rebuild_app_bar=False)

    def handle_view_change(view_name: str, label_name: Optional[str] = None):
        state["current_view"] = view_name
        state["current_label"] = label_name
        refresh_ui(rebuild_app_bar=False)

    def handle_search(query: str):
        state["search_query"] = query
        update_canvas()

    def handle_toggle_view_mode():
        state["is_grid_view"] = not state["is_grid_view"]
        refresh_ui(rebuild_app_bar=True)

    def handle_toggle_theme():
        state["is_dark"] = not state["is_dark"]
        refresh_ui(rebuild_app_bar=True)

    def handle_toggle_sidebar():
        state["is_sidebar_collapsed"] = not state["is_sidebar_collapsed"]
        refresh_ui(rebuild_app_bar=False)

    def handle_open_note_dialog(note: Note):
        dialog = NoteEditDialog(
            page=page,
            note=note,
            available_labels=state["labels"],
            on_save_note=handle_save_note,
            on_trash_note=handle_trash_note,
            is_dark=state["is_dark"]
        )
        dialog.show()

    def handle_open_label_dialog():
        dialog = LabelManagerDialog(
            page=page,
            labels=state["labels"],
            on_add_label=handle_add_label,
            on_rename_label=handle_rename_label,
            on_delete_label=handle_delete_label,
            is_dark=state["is_dark"]
        )
        dialog.show()

    def handle_add_label(name: str):
        if name not in state["labels"]:
            state["labels"].append(name)
            save_state()
            refresh_ui(rebuild_app_bar=False)

    def handle_rename_label(old_name: str, new_name: str):
        if old_name in state["labels"]:
            idx = state["labels"].index(old_name)
            state["labels"][idx] = new_name
            for n in state["notes"]:
                if old_name in n.labels:
                    n.labels = [new_name if l == old_name else l for l in n.labels]
            save_state()
            if state["current_label"] == old_name:
                state["current_label"] = new_name
            refresh_ui(rebuild_app_bar=False)

    def handle_delete_label(name: str):
        if name in state["labels"]:
            state["labels"].remove(name)
            for n in state["notes"]:
                if name in n.labels:
                    n.labels.remove(name)
            save_state()
            if state["current_label"] == name:
                state["current_view"] = "notes"
                state["current_label"] = None
            refresh_ui(rebuild_app_bar=False)

    def handle_show_about():
        is_dark = state["is_dark"]
        about_dialog = ft.AlertDialog(
            title=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LIGHTBULB_ROUNDED, color="#FBBC04", size=28),
                    ft.Text(
                        "About Google Keep in Python",
                        size=16,
                        weight=ft.FontWeight.W_600,
                        color="#E8EAED" if is_dark else "#202124"
                    )
                ],
                spacing=8
            ),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "A desktop and web notes application inspired by Google Keep, "
                            "built completely with Pure Python and Flet.",
                            size=13,
                            color="#E8EAED" if is_dark else "#202124"
                        ),
                        ft.Divider(color="#3C4043" if is_dark else "#E0E0E0"),
                        ft.Text("Features included:", size=13, weight=ft.FontWeight.BOLD, color="#E8EAED" if is_dark else "#202124"),
                        ft.Text("• Rich Text & Interactive Checklists (Todo items)", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• 11 Google Keep Pastel Color Themes", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Pinned & Others Sections", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Custom Tag / Label Manager & Sidebar Filter", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Realtime Search by Title, Content, or Label", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Archive & Trash with Restore / Empty Trash", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Light & Dark Theme Toggle", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                        ft.Text("• Safe Local JSON File Persistence", size=12, color="#9AA0A6" if is_dark else "#5F6368"),
                    ],
                    spacing=6,
                    tight=True
                ),
                width=380
            ),
            actions=[
                ft.TextButton("Awesome!", on_click=lambda e: page.pop_dialog())
            ],
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor="#303134" if is_dark else "#FFFFFF"
        )
        page.show_dialog(about_dialog)

    # Layout assembly
    body_row = ft.Row(
        controls=[
            sidebar_holder,
            ft.VerticalDivider(width=1, color="#3C4043" if state["is_dark"] else "#E0E0E0"),
            main_content_holder
        ],
        spacing=0,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.START
    )

    page.add(
        ft.Column(
            controls=[
                app_bar_holder,
                body_row
            ],
            spacing=0,
            expand=True
        )
    )

    # Initial Render
    refresh_ui()


if __name__ == "__main__":
    is_web = "--web" in sys.argv
    if is_web:
        ft.run(main, view=ft.AppView.WEB_BROWSER)
    else:
        ft.run(main)
