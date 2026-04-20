# Import all models so Base.metadata knows about every table.
# This file must be imported before create_all() is called.
from app.models.user import User, UserRole  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.order import Order, OrderItem, OrderStatus  # noqa: F401
