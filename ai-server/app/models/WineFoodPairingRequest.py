# app/models/wine_models.py 새로 생성
from pydantic import BaseModel
from typing import Optional

class WineFoodPairingRequest(BaseModel):
    id: int
    name: str
    type: str
    region: Optional[str] = None
    grape_variety: Optional[str] = None
    vintage: Optional[int] = None
    description: Optional[str] = None
    abv: Optional[float] = None
    sweet: Optional[int] = None
    fizzy: Optional[int] = None
    bold: Optional[int] = None
    tannic: Optional[int] = None
    acidic: Optional[int] = None
    pairings: Optional[str] = None
    notes: Optional[str] = None