from pydantic import BaseModel
from datetime import datetime

# Схема того, как файл выглядит в ответе
class FileResponse(BaseModel):
    id: int
    original_name: str
    version: int
    
    path: str 
    
    file_size: int
    created_at: datetime
    
    class Config:
        # Убедитесь, что from_attributes или orm_mode установлен, 
        # чтобы Pydantic мог читать данные из объекта SQLAlchemy
        from_attributes = True 

# Схема для ответа анализа
class AnalysisResponse(BaseModel):
  
    file_name: str
    version: int
    
    ai_comment: str