"""
Entidad Categorias
Modelo de categorias con SQLAlchemy.
"""
from uuid import uuid4

from sqlalchemy import Column, String, Text
from sqlalchemy import UUID
from sqlalchemy.orm import relationship

from database.config import Base


class Categoria(Base):
    """
    Modelo de Categoria que representa la tabla 'Categorias'

    Atributos:
        id_categoria: Identificador único de la categoria
        nombre_categoria: Nombre de la categoria
        descripcion: Descripcion de cada categoria
    """

    __tablename__ = "Categorias"

    id_categoria = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    nombre_categoria = Column(String(100), nullable=False, unique=True)
    descripcion = Column(Text, nullable=True)

    # Relación con productos (con cascade para borrado en cascada)
    productos = relationship(
        "Producto",
        back_populates="categoria",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Categoria(id_categoria={self.id_categoria}, nombre='{self.nombre_categoria}')>"