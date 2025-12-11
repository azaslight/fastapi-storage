from pydantic import BaseModel
from datetime import datetime

# Схема того, как файл выглядит в ответе
class FileResponse(BaseModel):
    id: int
    original_name: str
    version: int
    file_size: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Схема для ответа анализа
class AnalysisResponse(BaseModel):
    file_name: str
    ai_result: str