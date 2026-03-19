
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]  # .../alembic -> root proiect
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# alembic/env.py
import os
import sys
from pathlib import Path
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context
from dotenv import load_dotenv

# 0) Asigură-te că project root este în sys.path (2 nivele peste acest fișier)
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # .../alembic -> părintele e root
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 1) Config Alembic
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 2) Încarcă .env și setează URL-ul
load_dotenv()  # .env în root
DATABASE_URL = os.getenv("DATABASE_URL=postgresql://postgres:ParolaTa123!@localhost:5433/mydb")
config.set_main_option("sqlalchemy.url", DATABASE_URL)

# 3) Importă Base + MODELE din app/database
from app.database.db import Base
from app.database import models  # importă modulul ca Alembic să „vadă” toate tabelele

target_metadata = Base.metadata

# (opțional) exclude tabele sau customizează autogenerate
def include_object(object, name, type_, reflected, compare_to):
    if type_ == "table" and name == "alembic_version":
        return False
    return True

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        include_object=include_object,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        future=True,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=include_object,
            compare_type=True,
            compare_server_default=True,
        )
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
