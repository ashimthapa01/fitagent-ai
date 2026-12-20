
from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    SecretStr,
    ConfigDict
)


class UserRegister(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr

    password: SecretStr = Field(
        min_length=15,
        max_length=128
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    created_at: datetime
