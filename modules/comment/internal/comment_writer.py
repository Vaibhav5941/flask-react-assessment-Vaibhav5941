from datetime import datetime

from modules.comment.internal.comment_util import CommentUtil
from modules.comment.internal.store.comment_model import CommentModel
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.types import Comment, CommentDeletionResult, CreateCommentParams, DeleteCommentParams, UpdateCommentParams


class CommentWriter:
    @staticmethod
    def create_comment(*, params: CreateCommentParams) -> Comment:
        comment_model = CommentModel(
            task_id=params.task_id,
            account_id=params.account_id,
            content=params.content,
        )

        created_comment_model = CommentRepository.create_comment(comment_model=comment_model)
        return CommentUtil.to_comment(comment_model=created_comment_model)

    @staticmethod
    def update_comment(*, params: UpdateCommentParams) -> Comment:
        updated_comment_model = CommentRepository.update_comment(
            task_id=params.task_id, comment_id=params.comment_id, content=params.content
        )

        if updated_comment_model is None:
            from modules.comment.errors import CommentNotFoundError
            raise CommentNotFoundError("Comment not found")

        return CommentUtil.to_comment(comment_model=updated_comment_model)

    @staticmethod
    def delete_comment(*, params: DeleteCommentParams) -> CommentDeletionResult:
        success = CommentRepository.delete_comment(task_id=params.task_id, comment_id=params.comment_id)

        if not success:
            from modules.comment.errors import CommentNotFoundError
            raise CommentNotFoundError("Comment not found")

        return CommentDeletionResult(
            comment_id=params.comment_id,
            deleted_at=datetime.now(),
            success=True,
        )
