from datetime import datetime
from typing import List, Optional
import psycopg

from sqlalchemy import create_engine, ForeignKey, String, Integer, Float, DateTime, Boolean, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

# Configuration du moteur (SQLite pour l'exemple, facile à porter sur Postgres)
DATABASE_URL = "postgresql+psycopg://dbuser:dbpassword@localhost:5432/db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

# --- MODELES ---

class Machine(Base):
    __tablename__ = "machine"
    
    machine_code: Mapped[str] = mapped_column(String(16), primary_key=True)
    commissioning_date: Mapped[datetime] = mapped_column(DateTime)
    max_daily_capacity: Mapped[int] = mapped_column(Integer)
    model: Mapped[str] = mapped_column(String(32))
    production_line: Mapped[str] = mapped_column(String(16))
    location: Mapped[str] = mapped_column(String(16))
    criticality: Mapped[str] = mapped_column(String(8))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Relations
    incidents: Mapped[List["Incident"]] = relationship(back_populates="machine")
    temp_readings: Mapped[List["TemperatureReading"]] = relationship(back_populates="machine")
    press_readings: Mapped[List["PressureReading"]] = relationship(back_populates="machine")

class Operator(Base):
    __tablename__ = "operators"
    
    # Le badge haché sert de clé primaire
    operator_badge: Mapped[str] = mapped_column(String(64), primary_key=True)
    operator_name: Mapped[str] = mapped_column(String(100))
    
    incidents: Mapped[List["Incident"]] = relationship(back_populates="operator")

class Incident(Base):
    __tablename__ = "incidents"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    incident_id: Mapped[str] = mapped_column(String(20), unique=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    severity: Mapped[int] = mapped_column(Integer)
    comment: Mapped[Optional[str]] = mapped_column(Text)
    shift: Mapped[str] = mapped_column(String(20))
    
    machine_id: Mapped[str] = mapped_column(ForeignKey("machine.machine_code"))
    operator_id: Mapped[str] = mapped_column(ForeignKey("operators.operator_badge"))
    
    machine: Mapped["Machine"] = relationship(back_populates="incidents")
    operator: Mapped["Operator"] = relationship(back_populates="incidents")

class TemperatureReading(Base):
    __tablename__ = "temperature_readings"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    temperature_c: Mapped[float] = mapped_column(Float)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machine.machine_code"))
    
    machine: Mapped["Machine"] = relationship(back_populates="temp_readings")

class PressureReading(Base):
    __tablename__ = "pressure_readings"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    pressure_bar: Mapped[float] = mapped_column(Float)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machine.machine_code"))
    
    machine: Mapped["Machine"] = relationship(back_populates="press_readings")