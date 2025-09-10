from modules.application.errors import AppError


class CommentNotFoundError(AppError):
    def __init__(self, message: str = "Comment not found") -> None:
        super().__init__(message=message, code="COMMENT_ERR_01", http_status_code=404)


class CommentBadRequestError(AppError):
    def __init__(self, message: str = "Bad request") -> None:
        super().__init__(message=message, code="COMMENT_ERR_02", http_status_code=400)
