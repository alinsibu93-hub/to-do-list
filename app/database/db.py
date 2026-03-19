# app/database/db.py

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv(override=True)   # ← IMPORTANT


# 2. Citește URL-ul direct din .env (FĂRĂ fallback!)
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("⚠️ DATABASE_URL nu este setat! Verifică fișierul .env")

# 3. Convenții pentru migrări și constrângeri
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=NAMING_CONVENTION)

# 4. Creează engine-ul PostgreSQL
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)

# 5. Session maker
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    future=True
)

# 6. Declarative Base
Base = declarative_base(metadata=metadata)

# 7. Generator pentru dependency injection în FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()