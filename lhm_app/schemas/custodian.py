from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class CustodianCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    department: str = ""
    title: str = ""
    data_sources: str = ""


class CustodianUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    department: str | None = None
    title: str | None = None
    data_sources: str | None = None
    is_active: bool | None = None


class CustodianResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: str
    department: str
    title: str
    data_sources: str
    is_active: bool
    created_at: datetime
