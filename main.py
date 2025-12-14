import os
import shutil
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func # <-- ИСПРАВЛЕНИЕ: Добавлен func для max()
from typing import List

# Импортируем наши файлы
import models
import schemas
import database

# Создаем таблицы в базе данных при запуске
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

# Создаем папку storage, если её нет (туда будут падать файлы)
os.makedirs("storage", exist_ok=True)

# Функция для получения доступа к базе данных
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 1. ЗАГРУЗКА ФАЙЛА
@app.post("/files/upload", response_model=schemas.FileResponse)
def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Ищем максимальный номер версии для файла с этим именем (надежный способ)
    max_version = db.query(
        func.max(models.FileMetadata.version)
    ).filter(
        models.FileMetadata.original_name == file.filename
    ).scalar()

    # Определяем номер новой версии: если max_version - None (нет файла), то 1. Иначе max + 1.
    version = (max_version or 0) + 1

    # Генерируем новое имя файла
    name_part, ext_part = os.path.splitext(file.filename)
    new_filename = f"{name_part}_v{version}{ext_part}"
    file_location = f"storage/{new_filename}"

    # Сохраняем файл на диск компьютера
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Узнаем размер файла
    file_size = os.path.getsize(file_location)

    # Создаем запись в базе данных
    new_file = models.FileMetadata(
        original_name=file.filename,
        version=version,
        path=file_location, # <-- ИЗМЕНЕНО: file_path -> path
        file_size=file_size,
        uploaded_by=1
    )
    db.add(new_file)
    db.commit()
    db.refresh(new_file)

    return new_file

# 2. СПИСОК ФАЙЛОВ
@app.get("/files", response_model=List[schemas.FileResponse])
def get_files(db: Session = Depends(get_db)):
    return db.query(models.FileMetadata).all()

# 3. АНАЛИЗ ДОКУМЕНТА (MOCK AI)
@app.post("/files/{file_id}/analyze", response_model=schemas.AnalysisResponse) # <-- ИСПРАВЛЕНИЕ: Добавлен response_model
def analyze_file(file_id: int, db: Session = Depends(get_db)):
    # Ищем файл по ID
    file_item = db.query(models.FileMetadata).filter(models.FileMetadata.id == file_id).first()
    
    if not file_item:
        raise HTTPException(status_code=404, detail="File not found")

    # Простая имитация ИИ (смотрим на размер)
    size = file_item.file_size
    ai_message = "Анализ завершен."

    if size < 1000:
        ai_message = "Файл слишком маленький, недостаточно данных для глубокого анализа."
    elif size > 500000:
        ai_message = "Обнаружен крупный документ. Структура сложная, требуется внимание."
    else:
        ai_message = "Документ стандартного размера. Аномалий не выявлено."

    # Сохраняем результат в базу
    existing = db.query(models.FileAnalysis).filter(models.FileAnalysis.file_id == file_id).first()
    
    if existing:
        existing.result_text = ai_message
    else:
        new_analysis = models.FileAnalysis(file_id=file_id, result_text=ai_message)
        db.add(new_analysis)
    
    db.commit()

    # Возвращаем экземпляр Pydantic-схемы, а не словарь
    return schemas.AnalysisResponse( # <-- ИСПРАВЛЕНИЕ: Возвращается схема, а не словарь
        file_name=file_item.original_name,
        version=file_item.version,
        ai_comment=ai_message
    )

# 4. ПОЛУЧИТЬ РЕЗУЛЬТАТ АНАЛИЗА
@app.get("/files/{file_id}/analysis")
def get_analysis(file_id: int, db: Session = Depends(get_db)):
    analysis = db.query(models.FileAnalysis).filter(models.FileAnalysis.file_id == file_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"result": analysis.result_text}