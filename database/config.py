"""
Configuración de la base de datos
=================================
Configuraciones centralizadas para la conexión a la base de datos.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Cargar variables de entorno desde .env
load_dotenv()

# Obtener URL desde variable de entorno o usar MySQL local por defecto
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "mysql+pymysql://root:Ph1My23-MI1n+@localhost:3306/productos"

# Crear el motor (sin parámetros específicos de PostgreSQL)
engine = create_engine(
    DATABASE_URL,
    echo=True  # Muestra las consultas SQL en consola (útil para depuración)
)

# Fábrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base para los modelos
Base = declarative_base()

def get_db():
    """Generador de sesiones de base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Crear todas las tablas definidas en los modelos."""
    Base.metadata.create_all(bind=engine)