from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="AUTHOR")  # ADMIN, AUTHOR, VIEWER
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    diagrams = relationship("Diagram", back_populates="owner")

class Diagram(Base):
    __tablename__ = "diagrams"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    owner = relationship("User", back_populates="diagrams")
    blocks = relationship("Block", back_populates="diagram", cascade="all, delete-orphan")
    connections = relationship("Connection", back_populates="diagram", cascade="all, delete-orphan")

class Block(Base):
    __tablename__ = "blocks"
    id = Column(String(50), primary_key=True)
    diagram_id = Column(Integer, ForeignKey("diagrams.id"), nullable=False)
    type = Column(String(50), nullable=False)  # START, STOP, OPERATION, IO, CONDITION, WHILE, FOR
    content = Column(String(500), default="")
    position_x = Column(Float, default=0.0)
    position_y = Column(Float, default=0.0)
    diagram = relationship("Diagram", back_populates="blocks")

class Connection(Base):
    __tablename__ = "connections"
    id = Column(String(50), primary_key=True)
    diagram_id = Column(Integer, ForeignKey("diagrams.id"), nullable=False)
    from_block_id = Column(String(50), ForeignKey("blocks.id"), nullable=False)
    to_block_id = Column(String(50), ForeignKey("blocks.id"), nullable=False)
    label = Column(String(50), default="")  # TAK, NIE, or empty
    diagram = relationship("Diagram", back_populates="connections")

class ValidationResult(Base):
    __tablename__ = "validation_results"
    id = Column(Integer, primary_key=True, index=True)
    diagram_id = Column(Integer, ForeignKey("diagrams.id"), nullable=False)
    is_valid = Column(Integer, default=0)
    errors = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ExportHistory(Base):
    __tablename__ = "export_history"
    id = Column(Integer, primary_key=True, index=True)
    diagram_id = Column(Integer, ForeignKey("diagrams.id"), nullable=False)
    export_format = Column(String(10), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
