import uuid
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional


@dataclass
class ChecklistItem:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ""
    completed: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChecklistItem":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            text=data.get("text", ""),
            completed=data.get("completed", False)
        )


@dataclass
class Note:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    content: str = ""
    note_type: str = "text"  # "text" | "checklist"
    checklist_items: List[ChecklistItem] = field(default_factory=list)
    color: str = "default"  # "default", "peach", "sand", "yellow", "mint", "teal", "fog", "storm", "dusk", "blossom", "clay"
    is_pinned: bool = False
    is_archived: bool = False
    is_trashed: bool = False
    labels: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "note_type": self.note_type,
            "checklist_items": [item.to_dict() if isinstance(item, ChecklistItem) else item for item in self.checklist_items],
            "color": self.color,
            "is_pinned": self.is_pinned,
            "is_archived": self.is_archived,
            "is_trashed": self.is_trashed,
            "labels": list(self.labels),
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Note":
        checklist_raw = data.get("checklist_items", [])
        items = [
            ChecklistItem.from_dict(item) if isinstance(item, dict) else item
            for item in checklist_raw
        ]
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            title=data.get("title", ""),
            content=data.get("content", ""),
            note_type=data.get("note_type", "text"),
            checklist_items=items,
            color=data.get("color", "default"),
            is_pinned=data.get("is_pinned", False),
            is_archived=data.get("is_archived", False),
            is_trashed=data.get("is_trashed", False),
            labels=data.get("labels", []),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat())
        )
