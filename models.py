from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class FileMetadata(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    original_name = Column(String, index=True) # Имя файла: "dok.pdf"
    version = Column(Integer, default=1)      # Версия: 1, 2...
    
    # ИСПРАВЛЕНИЕ: file_path -> path
    path = Column(String)                     # Где лежит: "storage/dok_v1.pdf" 
    
    file_size = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(Integer, default=1)  # Заглушка (как просили в ТЗ)

    # Связь с таблицей анализа
    analysis = relationship("FileAnalysis", back_populates="file", uselist=False)

class FileAnalysis(Base):
    __tablename__ = "analysis"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"))
    result_text = Column(Text)              # Ответ от "ИИ"
    created_at = Column(DateTime, default=datetime.utcnow)

    file = relationship("FileMetadata", back_populates="analysis")