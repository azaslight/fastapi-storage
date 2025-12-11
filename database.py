from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Мы используем SQLite — это создает файл app.db прямо в папке проекта.
# Это проще всего для проверки.
SQLALCHEMY_DATABASE_URL = "sqlite:///./app.db"

# Создаем движок базы данных
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Создаем сессию (через неё мы будем сохранять и читать данные)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()