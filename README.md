<<<<<<< HEAD
# 📝 Google Keep Notes in Pure Python

A Google Keep desktop and web application built with **Pure Python** and **Flet** (Material Design 3).

---

## ✨ Features

- 🎨 **11 Google Keep Pastel Color Themes**: Custom light and dark color schemes matching the authentic Google Keep palette.
- 📌 **Pinned & Others Sections**: Pin crucial notes to stay pinned at the top.
- ✅ **Interactive Checklists & Plain Text**: Switch seamlessly between multiline notes and interactive todo checkboxes with completion strike-through.
- 🏷️ **Labels & Tag Manager**: Create, rename, delete custom labels, and filter notes from the sidebar.
- 🔍 **Realtime Search**: Instant debounced search filtering across titles, note bodies, checklist items, and tags.
- 🗑️ **Archive & Trash Views**: Soft delete with one-click restore, permanent deletion, and empty trash capability.
- 🌗 **Dark Mode & Light Mode**: Fluid toggle between sleek dark mode and vibrant light mode.
- 📐 **Grid View & List View**: Switch between responsive card grid and centered single-column layout.
- 💾 **Local JSON Persistence**: All notes, labels, and states are safely stored in human-readable `notes_data.json`.

---

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application

#### **Desktop Window Mode (Default)**
```bash
python main.py
```

#### **Web Browser Mode**
```bash
python main.py --web
```

---

## 📂 Project Structure

```
keep-notes-app/
├── components/
│   ├── __init__.py
│   ├── app_bar.py        # Top header with search, theme & view toggles
│   ├── color_picker.py   # Pastel swatch selector
│   ├── colors.py         # Google Keep color tokens (light/dark)
│   ├── label_dialog.py   # Modal for creating & editing labels
│   ├── note_card.py      # Interactive note card widget
│   ├── note_creator.py   # Expandable 'Take a note...' widget
│   ├── note_dialog.py    # Full modal editor for notes
│   ├── notes_grid.py     # Main canvas with Pinned & Others sections
│   └── sidebar.py        # Collapsible Navigation Drawer
├── models/
│   ├── __init__.py
│   └── note.py           # Note & ChecklistItem data models
├── storage/
│   ├── __init__.py
│   └── db.py             # JSON persistence engine with atomic saving
├── main.py               # Main application entry point
├── notes_data.json       # Local database (auto-created)
├── requirements.txt      # Python dependencies
└── README.md             # Documentation
```
=======
# keep-notes-app
>>>>>>> 956431320dc658c8d3acf7cdf75c05ff71cbcdb1
