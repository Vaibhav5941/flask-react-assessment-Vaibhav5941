from typing import List, Optional

from pymongo.collection import Collection

from modules.application.repository import ApplicationRepository
from modules.comment.internal.store.comment_model import CommentModel


class CommentRepository(ApplicationRepository):
    @classmethod
    def collection(cls) -> Collection:
        if cls._collection is None:
            cls._collection = cls._get_client().get_database().get_collection(CommentModel.get_collection_name())
        return cls._collection

    @classmethod
    def create_comment(cls, comment_model: CommentModel) -> CommentModel:
        comment_dict = comment_model.to_bson()
        result = cls.collection().insert_one(comment_dict)
        comment_model.id = result.inserted_id
        return comment_model

    @classmethod
    def get_comment_by_id(cls, task_id: str, comment_id: str) -> Optional[CommentModel]:
        from bson import ObjectId

        query = {"_id": ObjectId(comment_id), "task_id": task_id, "active": True}
        comment_data = cls.collection().find_one(query)
        return CommentModel.from_bson(comment_data) if comment_data else None

    @classmethod
    def get_comments_by_task_id(
        cls, task_id: str, skip: int = 0, limit: int = 10, sort_by: str = "created_at", sort_direction: int = -1
    ) -> List[CommentModel]:
        query = {"task_id": task_id, "active": True}
        cursor = cls.collection().find(query).sort(sort_by, sort_direction).skip(skip).limit(limit)
        return [CommentModel.from_bson(comment_data) for comment_data in cursor]

    @classmethod
    def count_comments_by_task_id(cls, task_id: str) -> int:
        query = {"task_id": task_id, "active": True}
        return cls.collection().count_documents(query)

    @classmethod
    def update_comment(cls, task_id: str, comment_id: str, content: str) -> Optional[CommentModel]:
        from bson import ObjectId
        from datetime import datetime

        query = {"_id": ObjectId(comment_id), "task_id": task_id, "active": True}
        update = {"$set": {"content": content, "updated_at": datetime.now()}}
        result = cls.collection().update_one(query, update)
        
        if result.modified_count > 0:
            return cls.get_comment_by_id(task_id, comment_id)
        return None

    @classmethod
    def delete_comment(cls, task_id: str, comment_id: str) -> bool:
        from bson import ObjectId
        from datetime import datetime

        query = {"_id": ObjectId(comment_id), "task_id": task_id, "active": True}
        update = {"$set": {"active": False, "updated_at": datetime.now()}}
        result = cls.collection().update_one(query, update)
        return result.modified_count > 0
