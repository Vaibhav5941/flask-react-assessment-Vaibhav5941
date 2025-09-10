from typing import List

from modules.application.common.types import PaginationParams, PaginationResult, SortParams
from modules.comment.internal.comment_util import CommentUtil
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.types import Comment, GetCommentParams, GetPaginatedCommentsParams


class CommentReader:
    @staticmethod
    def get_comment(*, params: GetCommentParams) -> Comment:
        comment_model = CommentRepository.get_comment_by_id(task_id=params.task_id, comment_id=params.comment_id)
        if comment_model is None:
            from modules.comment.errors import CommentNotFoundError
            raise CommentNotFoundError("Comment not found")

        return CommentUtil.to_comment(comment_model=comment_model)

    @staticmethod
    def get_paginated_comments(*, params: GetPaginatedCommentsParams) -> PaginationResult[Comment]:
        pagination_params = params.pagination_params
        sort_params = params.sort_params

        total_count = CommentRepository.count_comments_by_task_id(task_id=params.task_id)

        if total_count == 0:
            return PaginationResult(
                items=[],
                total_count=0,
                page=pagination_params.page,
                size=pagination_params.size,
                total_pages=0,
            )

        sort_by = "created_at"
        sort_direction = -1  # Default to descending (newest first)

        if sort_params:
            sort_by = sort_params.sort_by
            sort_direction = sort_params.sort_direction.numeric_value

        skip = (pagination_params.page - 1) * pagination_params.size + pagination_params.offset
        limit = pagination_params.size

        comment_models = CommentRepository.get_comments_by_task_id(
            task_id=params.task_id, skip=skip, limit=limit, sort_by=sort_by, sort_direction=sort_direction
        )

        comments = [CommentUtil.to_comment(comment_model=comment_model) for comment_model in comment_models]
        total_pages = (total_count + pagination_params.size - 1) // pagination_params.size if pagination_params.size > 0 else 0

        return PaginationResult(
            items=comments,
            total_count=total_count,
            page=pagination_params.page,
            size=pagination_params.size,
            total_pages=total_pages,
        )
