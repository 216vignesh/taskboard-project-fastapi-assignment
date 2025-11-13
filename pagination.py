import base64
import json
from typing import Optional, List, Generic, TypeVar, Dict, Any
from pydantic import BaseModel, Field

T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    
    items: List[T] = Field(description="List of items in this page")
    next_cursor: Optional[str] = Field(
        None,
        description="Cursor for fetching the next page"
    )
    previous_cursor: Optional[str] = Field(
        None,
        description="Cursor for fetching the previous page"
    )
    total: int = Field(default=0, description="Total count of all items")
    
    class Config:
        arbitrary_types_allowed = True


class CursorPaginationParams:
    
    
    def __init__(
        self,
        limit: int = 10,
        cursor: Optional[str] = None,
        direction: str = "next"
    ):
        
        
        self.limit = max(1, min(limit, 100))
        self.cursor = cursor
        self.direction = direction
    
    def decode_cursor(self) -> Optional[Dict[str, Any]]:
        
        if not self.cursor:
            return None
        
        try:
            
            decoded_bytes = base64.b64decode(self.cursor)
            decoded_str = decoded_bytes.decode('utf-8')
            
            cursor_data = json.loads(decoded_str)
            return cursor_data
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            print(f"Error decoding cursor: {e}")
            return None
    
    @staticmethod
    def encode_cursor(cursor_data: Dict[str, Any]) -> str:
        
        try:
            
            json_str = json.dumps(cursor_data)
            
            encoded_bytes = base64.b64encode(json_str.encode('utf-8'))
            
            return encoded_bytes.decode('utf-8')
        except Exception as e:
            print(f"Error encoding cursor: {e}")
            return None
    
    def get_skip_and_limit(self) -> tuple[int, int]:
        
        return (0, self.limit + 1)
    
    def validate_cursor_format(self) -> bool:
        
        if self.cursor is None:
            return True
        
        decoded = self.decode_cursor()
        return decoded is not None


class PaginationHelper:
    
    
    @staticmethod
    def build_pagination_response(
        items: List[Any],
        total: int,
        limit: int,
        has_more: bool = False,
        last_id: Optional[str] = None,
        include_previous: bool = False,
        previous_id: Optional[str] = None
    ) -> Dict[str, Any]:
        
        response = {
            "items": items,
            "next_cursor": None,
            "previous_cursor": None,
            "total": total
        }
        
        
        if has_more and last_id:
            next_cursor_data = {"_id": str(last_id)}
            response["next_cursor"] = CursorPaginationParams.encode_cursor(next_cursor_data)
        
        
        if include_previous and previous_id:
            previous_cursor_data = {"_id": str(previous_id)}
            response["previous_cursor"] = CursorPaginationParams.encode_cursor(previous_cursor_data)
        
        return response
    
    @staticmethod
    def get_cursor_query_filter(
        cursor_obj_id: Optional[str],
        direction: str = "next"
    ) -> Dict[str, Any]:
        
        from bson import ObjectId
        
        if not cursor_obj_id:
            return {}
        
        try:
            obj_id = ObjectId(cursor_obj_id)
            
            if direction == "previous":
                return {"_id": {"$lt": obj_id}}
            else:  # default to "next"
                return {"_id": {"$gt": obj_id}}
        except Exception as e:
            print(f"Error building cursor query filter: {e}")
            return {}
    
    @staticmethod
    def should_include_previous_page(
        current_position: int,
        total: int
    ) -> bool:
        
        return current_position > 0
    
    @staticmethod
    def should_include_next_page(
        current_position: int,
        limit: int,
        total: int
    ) -> bool:
        
        return current_position + limit < total


class PaginationValidator:
    
    
    @staticmethod
    def validate_limit(limit: int, min_limit: int = 1, max_limit: int = 100) -> int:
        
        return max(min_limit, min(limit, max_limit))
    
    @staticmethod
    def validate_cursor(cursor: Optional[str]) -> bool:
        
        if cursor is None:
            return True
        
        try:
            decoded = base64.b64decode(cursor)
            json.loads(decoded.decode('utf-8'))
            return True
        except Exception:
            return False
