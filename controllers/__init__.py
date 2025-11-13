# Re-export all routers for easier imports
from . import task_controller
from . import category_controller
from . import tag_controller

__all__ = [
    "task_controller",
    "category_controller",
    "tag_controller",
]
