from sqlalchemy import Column, Integer, String, Text, DECIMAL, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Wine(Base):
    __tablename__ = "wines"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    vintage = Column(Integer)
    winery = Column(String(100))
    country = Column(String(50))
    region = Column(String(50))
    price = Column(Integer)
    img_url = Column(String(200))
    abv = Column(DECIMAL)
    type = Column(String(20))
    description = Column(Text)
    rating = Column(DECIMAL)
    expert_rating = Column(DECIMAL)
    
    # 관계 정의
    taste_profiles = relationship("TasteProfile", back_populates="wine")
    grape_varieties = relationship("GrapeVariety", back_populates="wine")
    notes = relationship("WineNote", back_populates="wine")
    pairings = relationship("Pairing", back_populates="wine")

class TasteProfile(Base):
    __tablename__ = "taste_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    wine_id = Column(Integer, ForeignKey("wines.id"))
    bold = Column(Integer)  # light_bold 특성
    tannic = Column(Integer)  # smooth_tannic 특성
    sweet = Column(Integer)  # dry_sweet 특성
    acidic = Column(Integer)  # soft_acidic 특성
    fizzy = Column(Integer)  # gentle_fizzy 특성
    
    wine = relationship("Wine", back_populates="taste_profiles")

class GrapeVariety(Base):
    __tablename__ = "grape_varieties"
    
    id = Column(Integer, primary_key=True, index=True)
    wine_id = Column(Integer, ForeignKey("wines.id"))
    name = Column(String(50))
    percent = Column(Integer)
    
    wine = relationship("Wine", back_populates="grape_varieties")

class WineNote(Base):
    __tablename__ = "wine_notes"
    
    id = Column(Integer, primary_key=True, index=True)
    wine_id = Column(Integer, ForeignKey("wines.id"))
    note_id = Column(Integer, ForeignKey("notes.id"))
    mention_cnt = Column(Integer)
    
    wine = relationship("Wine", back_populates="notes")
    note = relationship("Note")

class Note(Base):
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    aroma = Column(String(100))

class Food(Base):
    __tablename__ = "foods"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50))

class Pairing(Base):
    __tablename__ = "pairings"
    
    id = Column(Integer, primary_key=True, index=True)
    wine_id = Column(Integer, ForeignKey("wines.id"))
    food_id = Column(Integer, ForeignKey("foods.id"))
    
    wine = relationship("Wine", back_populates="pairings")
    food = relationship("Food")