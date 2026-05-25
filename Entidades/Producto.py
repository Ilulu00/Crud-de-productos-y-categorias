"""
Entidad Productos
Modelo de Producto con SQLAlchemy
"""
from uuid import uuid4

from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy import UUID
from sqlalchemy.orm import relationship

from database.config import Base


class Producto(Base):
    """
    Modelo de Producto que representa la tabla 'productos'

    Atributos:
        id_producto: Identificador unico del producto
        nombre_producto: Nombre del producto
        precio_producto: Precio del producto
        stock: Cantidad en stock
        id_categoria: ID de la categoria a la que pertenece
    """

    __tablename__ = "productos"

    id_producto = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    nombre_producto = Column(String(200), nullable=False, index=True)
    precio_producto = Column(Float, nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    id_categoria = Column(
        UUID(as_uuid=True), ForeignKey("Categorias.id_categoria"), nullable=False
    )

    categoria = relationship(
        "Categoria", back_populates="productos", foreign_keys=[id_categoria]
    )

    def __repr__(self):
        return (
            f"<ID Producto: {self.id_producto}\n"
            f"Nombre del producto: {self.nombre_producto}\n"
            f"Precio del producto: {self.precio_producto}\n"
            f"Cantidad actual: {self.stock}>"
        )