# When Alembic runs --autogenerate, it looks at Base.metadata.
# If a model isn't imported, Alembic won't know about it.

from app.models.user import User
from app.models.dish import Dish
from app.models.menu import Menu, MenuDish
from app.models.optout import Optout
from app.models.waste_log import WasteLog
from app.models.attendance_log import AttendanceLog
from app.models.credit_transaction import CreditTransaction
from app.models.notification import Notification

__all__ = [
    "User",
    "Dish",
    "Menu",
    "MenuDish",
    "Optout",
    "WasteLog",
    "AttendanceLog",
    "CreditTransaction",
    "Notification",
]
