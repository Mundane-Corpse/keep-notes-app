import json
import os
from typing import List, Tuple, Dict, Any, Optional
from models.note import Note, ChecklistItem


DEFAULT_STORAGE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "notes_data.json")


def get_default_sample_notes() -> List[Note]:
    sample_1 = Note(
        title="🌟 Welcome to Google Keep in Python!",
        content="Welcome to your personal notes manager built with pure Python & Flet.\n\n"
                "• Click anywhere on a note to edit it.\n"
                "• Change background colors with the palette.\n"
                "• Pin important notes to keep them at the top.\n"
                "• Add tags & labels from the navigation drawer.\n"
                "• Search anything instantly from the top search bar!",
        note_type="text",
        color="sand",
        is_pinned=True,
        labels=["Personal"]
    )
    sample_2 = Note(
        title="🛒 Weekend Groceries & Prep",
        note_type="checklist",
        checklist_items=[
            ChecklistItem(text="Organic almond milk", completed=True),
            ChecklistItem(text="Fresh avocados & limes", completed=False),
            ChecklistItem(text="Sourdough bread", completed=False),
            ChecklistItem(text="Greek yogurt", completed=True),
            ChecklistItem(text="Dark roast coffee beans", completed=False),
        ],
        color="mint",
        is_pinned=True,
        labels=["Personal"]
    )
    sample_3 = Note(
        title="💡 Python Project Ideas",
        content="1. Google Keep Desktop / Web App in Flet\n"
                "2. Automated File Organizer\n"
                "3. Realtime Chat & Webhook Monitor\n"
                "4. Personal Finance & Budget Tracker",
        note_type="text",
        color="dusk",
        is_pinned=False,
        labels=["Work", "Ideas"]
    )
    sample_4 = Note(
        title="📚 Reading List 2026",
        note_type="checklist",
        checklist_items=[
            ChecklistItem(text="Designing Data-Intensive Applications", completed=True),
            ChecklistItem(text="Fluent Python (2nd Edition)", completed=False),
            ChecklistItem(text="Clean Code & Architecture", completed=False),
        ],
        color="blossom",
        is_pinned=False,
        labels=["Personal", "Ideas"]
    )
    return [sample_1, sample_2, sample_3, sample_4]


class NotesDB:
    def __init__(self, filepath: str = DEFAULT_STORAGE_FILE):
        self.filepath = filepath
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.filepath):
            initial_labels = ["Personal", "Work", "Ideas"]
            initial_notes = get_default_sample_notes()
            self.save_all(initial_notes, initial_labels)

    def load_all(self) -> Tuple[List[Note], List[str]]:
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                labels = data.get("labels", ["Personal", "Work", "Ideas"])
                raw_notes = data.get("notes", [])
                notes = [Note.from_dict(n) for n in raw_notes]
                return notes, labels
        except Exception as e:
            print(f"Error loading notes: {e}")
            return [], ["Personal", "Work", "Ideas"]

    def save_all(self, notes: List[Note], labels: List[str]):
        data = {
            "labels": labels,
            "notes": [n.to_dict() for n in notes]
        }
        # Write to temporary file first for atomic safety
        temp_file = f"{self.filepath}.tmp"
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            if os.path.exists(self.filepath):
                os.replace(temp_file, self.filepath)
            else:
                os.rename(temp_file, self.filepath)
        except Exception as e:
            print(f"Error saving notes: {e}")
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass
