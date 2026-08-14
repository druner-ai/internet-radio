from pydantic import BaseModel, Field
from typing import List, Optional


class Stream(BaseModel):
    """Один аудиопоток радиостанции."""
    bitrate: int = Field(gt=0, le=320)
    url: str = Field(min_length=1)


class Station(BaseModel):
    id: str
    name: str = Field(min_length=1, max_length=200)
    genre: str = Field(min_length=1, max_length=50)
    streams: List[Stream] = Field(default_factory=list)
    description: Optional[str] = Field(default=None, max_length=200)
    # Legacy поля для обратной совместимости
    url: Optional[str] = None
    bitrate: Optional[int] = Field(default=None, gt=0)
