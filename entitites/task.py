from datetime import datetime
from bson import ObjectId
from typing import Optional

class Task:
    def __init__(self,title:str, description: str, due_date: Optional[str] = None, status: str = "pending", deleted: bool = False, _id: Optional[ObjectId] = None):
        self._id = _id or ObjectId()
        self.title = title
        self.description = description
        self.due_date = due_date
        self.status = status
        self.deleted = deleted
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> dict:
        return {
            "_id" : self._id,
            "title": self.title,
            "description":self.description,
            "due_date": self.due_date,
            "status": self.status,
            "deleted": self.deleted,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
