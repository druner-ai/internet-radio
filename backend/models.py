from pydantic import BaseModel, Field
from typing import Optional


class Station(BaseModel):
    id: str
    name: str = Field(min_length=1, max_length=200)
    genre: str = Field(min_length=1, max_length=50)
    url: str
    bitrate: Optional[int] = Field(default=None, gt=0)
