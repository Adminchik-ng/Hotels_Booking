from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str


class StatusResponse(BaseModel):
    status: str
