from pydantic import BaseModel, Field

from app.schemas.category import CategoryOut


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    price: float = Field(gt=0, description="Must be greater than 0")
    stock: int = Field(ge=0, default=0)
    category_id: int
    is_active: bool = True


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    category_id: int | None = None
    is_active: bool | None = None


class ProductOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    name: str
    description: str | None
    price: float
    stock: int
    is_active: bool
    category_id: int
    category: CategoryOut
