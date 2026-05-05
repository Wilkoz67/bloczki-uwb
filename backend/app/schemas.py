from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class BlockBase(BaseModel):
    id: str
    type: str
    content: str = ""
    position_x: float = 0.0
    position_y: float = 0.0

class BlockCreate(BlockBase):
    pass

class BlockOut(BlockBase):
    diagram_id: int
    class Config:
        from_attributes = True

class ConnectionBase(BaseModel):
    id: str
    from_block_id: str
    to_block_id: str
    label: str = ""

class ConnectionCreate(ConnectionBase):
    pass

class ConnectionOut(ConnectionBase):
    diagram_id: int
    class Config:
        from_attributes = True

class DiagramCreate(BaseModel):
    name: str
    description: str = ""

class DiagramUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    blocks: Optional[List[BlockBase]] = None
    connections: Optional[List[ConnectionBase]] = None

class DiagramOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
    updated_at: datetime
    owner_id: Optional[int] = None
    blocks: List[BlockOut] = []
    connections: List[ConnectionOut] = []
    class Config:
        from_attributes = True

class DiagramSummary(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class ValidationOut(BaseModel):
    is_valid: bool
    errors: List[str]

class PseudocodeOut(BaseModel):
    pseudocode: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "AUTHOR"

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    token: str
    user: UserOut
