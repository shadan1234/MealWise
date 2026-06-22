from fastapi import HTTPException, status

class NotFoundException(HTTPException):
    def __init__(self, item_name: str = "Item"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{item_name} not found"
        )

class DeadlinePassedException(HTTPException):
    def __init__(self, action: str = "action"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The deadline has passed for this {action}."
        )

class InsufficientCreditsException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You do not have enough credits to perform this action."
        )
