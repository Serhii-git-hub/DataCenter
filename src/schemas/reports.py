from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel


class StockRow(BaseModel):
    sku: str
    name: str
    category: str
    quantity: int
    reserved: int

class StockReport(BaseModel):
    rows: List[StockRow]
    total_items: int

class ShortageRow(BaseModel):
    sku: str
    name: str
    available: int
    min_stock: int

class ShortageReport(BaseModel):
    rows: List[ShortageRow]
    total_items: int

class MovementRow(BaseModel):
    created_at: datetime
    type: Literal["receipt", "reserve", "issue", "unreserve", "write_off"]
    part_name: str
    quantity: int
    user_name: str

class MovementReport(BaseModel):
    rows: List[MovementRow]
    total_operations: int
    by_type: dict[str, int]

class RequestUsageRow(BaseModel):
    request_id: int
    device: str
    part_name: str
    quantity: int

class RequestUsageReport(BaseModel):
    rows: List[RequestUsageRow]
    total_quantity: int