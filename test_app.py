import os
import unittest
from models.note import Note, ChecklistItem
from storage.db import NotesDB


class TestKeepNotesApp(unittest.TestCase):
    def setUp(self):
        self.test_db_file = os.path.join(os.path.dirname(__file__), "test_notes.json")
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)
        self.db = NotesDB(self.test_db_file)

    def tearDown(self):
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)

    def test_initialization(self):
        notes, labels = self.db.load_all()
        self.assertGreater(len(notes), 0)
        self.assertIn("Personal", labels)
        self.assertIn("Work", labels)

    def test_create_and_save_note(self):
        notes, labels = self.db.load_all()
        new_note = Note(
            title="Meeting Notes",
            content="Discuss Q3 goals and roadmap.",
            note_type="text",
            color="mint",
            is_pinned=True,
            labels=["Work"]
        )
        notes.insert(0, new_note)
        self.db.save_all(notes, labels)

        loaded_notes, loaded_labels = self.db.load_all()
        found = next((n for n in loaded_notes if n.title == "Meeting Notes"), None)
        self.assertIsNotNone(found)
        self.assertEqual(found.color, "mint")
        self.assertTrue(found.is_pinned)
        self.assertIn("Work", found.labels)

    def test_checklist_note(self):
        notes, labels = self.db.load_all()
        checklist_note = Note(
            title="Packing List",
            note_type="checklist",
            checklist_items=[
                ChecklistItem(text="Passport", completed=True),
                ChecklistItem(text="Laptop charger", completed=False)
            ],
            color="peach"
        )
        notes.append(checklist_note)
        self.db.save_all(notes, labels)

        loaded_notes, _ = self.db.load_all()
        found = next((n for n in loaded_notes if n.title == "Packing List"), None)
        self.assertIsNotNone(found)
        self.assertEqual(len(found.checklist_items), 2)
        self.assertTrue(found.checklist_items[0].completed)
        self.assertFalse(found.checklist_items[1].completed)

    def test_archive_and_trash_workflow(self):
        notes, labels = self.db.load_all()
        note = notes[0]
        note.is_archived = True
        self.db.save_all(notes, labels)

        loaded, _ = self.db.load_all()
        self.assertTrue(loaded[0].is_archived)

        # Trash note
        loaded[0].is_trashed = True
        self.db.save_all(loaded, labels)

        loaded2, _ = self.db.load_all()
        self.assertTrue(loaded2[0].is_trashed)

        # Restore note
        loaded2[0].is_trashed = False
        self.db.save_all(loaded2, labels)

        loaded3, _ = self.db.load_all()
        self.assertFalse(loaded3[0].is_trashed)

    def test_label_management(self):
        notes, labels = self.db.load_all()
        labels.append("Urgent")
        notes[0].labels.append("Urgent")
        self.db.save_all(notes, labels)

        loaded_notes, loaded_labels = self.db.load_all()
        self.assertIn("Urgent", loaded_labels)
        self.assertIn("Urgent", loaded_notes[0].labels)

        # Rename label
        idx = loaded_labels.index("Urgent")
        loaded_labels[idx] = "Critical"
        for n in loaded_notes:
            if "Urgent" in n.labels:
                n.labels = ["Critical" if l == "Urgent" else l for l in n.labels]
        self.db.save_all(loaded_notes, loaded_labels)

        reloaded_notes, reloaded_labels = self.db.load_all()
        self.assertIn("Critical", reloaded_labels)
        self.assertNotIn("Urgent", reloaded_labels)
        self.assertIn("Critical", reloaded_notes[0].labels)

    def test_components_instantiation(self):
        import flet as ft
        from components import (
            KeepAppBar,
            KeepSidebar,
            NoteCreator,
            NotesGrid,
            NoteCard,
            ColorPickerRow,
            LabelManagerDialog,
            NoteEditDialog
        )

        notes, labels = self.db.load_all()
        # Test App Bar
        app_bar = KeepAppBar(lambda: None, lambda q: None, lambda: None, lambda: None, lambda: None)
        self.assertIsNotNone(app_bar)

        # Test Sidebar
        sidebar = KeepSidebar('notes', None, labels, lambda v, l: None, lambda: None)
        self.assertIsNotNone(sidebar)

        # Test NoteCreator
        creator = NoteCreator(lambda n: None, labels)
        expanded = creator._build_expanded()
        self.assertIsNotNone(expanded)

        # Test NotesGrid in regular and trash views
        grid_normal = NotesGrid(notes, 'notes', None, '', lambda n: None, lambda n: None, lambda n, c: None, lambda n: None, lambda n: None, lambda n: None, lambda n: None, lambda: None, lambda n, i, c: None)
        self.assertIsNotNone(grid_normal)

        grid_trash = NotesGrid(notes, 'trash', None, '', lambda n: None, lambda n: None, lambda n, c: None, lambda n: None, lambda n: None, lambda n: None, lambda n: None, lambda: None, lambda n, i, c: None)
        self.assertIsNotNone(grid_trash)

        # Test NoteCard
        card = NoteCard(notes[0], lambda n: None, lambda n: None, lambda n, c: None, lambda n: None, lambda n: None, lambda n: None, lambda n: None, lambda n, i, c: None)
        self.assertIsNotNone(card)

        # Test ColorPickerRow
        picker = ColorPickerRow("mint", lambda c: None)
        self.assertIsNotNone(picker)

        # Test LabelManagerDialog & NoteEditDialog
        page_mock = ft.Page
        label_dlg = LabelManagerDialog(page_mock, labels, lambda l: None, lambda o, n: None, lambda l: None)
        self.assertIsNotNone(label_dlg)

        edit_dlg = NoteEditDialog(page_mock, notes[0], labels, lambda n: None, lambda n: None)
        self.assertIsNotNone(edit_dlg)


if __name__ == "__main__":
    unittest.main()

