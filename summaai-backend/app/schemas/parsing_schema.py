from pydantic import BaseModel
from typing import Optional

class ParsingResponse(BaseModel):
    status: str
    filename: str
    characters: int
    words: int
    preview: Optional[str] = None