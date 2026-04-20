from datetime import datetime

from pydantic import BaseModel, Field

from app.models.order import OrderStatus


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, description="Must be at least 1")


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1, description="At least one item required")
    shipping_address: str = Field(min_length=10, max_length=500)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderItemOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    product_id: int
    quantity: int
    unit_price: float


class OrderOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    user_id: int
    status: OrderStatus
    total: float
    shipping_address: str
    created_at: datetime
    items: list[OrderItemOut]
