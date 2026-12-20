class TaskBoardError(Exception):
    """Base error shown cleanly to the user (no traceback)."""
class ValidationError(TaskBoardError): pass
class NotFoundError(TaskBoardError): pass
