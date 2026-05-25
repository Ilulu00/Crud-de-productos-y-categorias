"""
Operaciones CRUD para Producto (incluye delete y manejo de proveedor)
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from Entidades.Producto import Producto
from Entidades.Categoria import Categoria   



class ProductoCRUD:
    def __init__(self, db: Session):
        self.db = db

    def crear_producto(
        self,
        nombre_producto: str,
        precio_producto: float,
        stock: int,
        id_categoria: UUID,
    ) -> Producto:
        """
        Crear un nuevo producto con validaciones.
        """

        if not nombre_producto or len(nombre_producto.strip()) == 0:
            raise ValueError("El nombre del producto es obligatorio.")
        if len(nombre_producto) > 200:  
            raise ValueError("El nombre no puede superar los 200 caracteres.")

        if precio_producto <= 0:
            raise ValueError("El precio debe ser mayor a 0.")
        if stock < 0:
            raise ValueError("El stock no puede ser negativo.")


        categoria = self.db.query(Categoria).filter(Categoria.id_categoria == id_categoria).first()
        if not categoria:
            raise ValueError("La categoría especificada no existe.")

        producto = Producto(
            nombre_producto=nombre_producto.strip(),
            precio_producto=precio_producto,
            stock=stock,
            id_categoria=id_categoria,
        )
        self.db.add(producto)
        self.db.commit()
        self.db.refresh(producto)
        return producto


    def obtener_producto(self, id_producto: UUID) -> Optional[Producto]:
        return self.db.query(Producto).filter(Producto.id_producto == id_producto).first()

    def obtener_productos(self, skip: int = 0, limit: int = 100) -> List[Producto]:
        return self.db.query(Producto).offset(skip).limit(limit).all()

    def obtener_productos_por_categoria(self, id_categoria: UUID) -> List[Producto]:
        return self.db.query(Producto).filter(Producto.id_categoria == id_categoria).all()

    def buscar_productos_por_nombre(self, nombre_producto: str) -> List[Producto]:

        return self.db.query(Producto).filter(Producto.nombre_producto.contains(nombre_producto)).all()


    def actualizar_producto(self, id_producto: UUID, **kwargs) -> Optional[Producto]:
        """
        Actualiza un producto. Campos permitidos:
        nombre_producto, precio_producto, stock, id_categoria
        """
        producto = self.obtener_producto(id_producto)
        if not producto:
            return None

        if "nombre_producto" in kwargs:
            nombre = kwargs.pop("nombre_producto")
            if not nombre or len(nombre.strip()) == 0:
                raise ValueError("El nombre del producto es obligatorio.")
            if len(nombre) > 200:
                raise ValueError("El nombre no puede superar los 200 caracteres.")
            producto.nombre_producto = nombre.strip()


        if "precio_producto" in kwargs:
            precio = kwargs.pop("precio_producto")
            if precio <= 0:
                raise ValueError("El precio debe ser mayor a 0.")
            producto.precio_producto = precio


        if "stock" in kwargs:
            nuevo_stock = kwargs.pop("stock")
            if nuevo_stock < 0:
                raise ValueError("El stock no puede ser negativo.")
            producto.stock = nuevo_stock

        if "id_categoria" in kwargs:
            id_cat = kwargs.pop("id_categoria")
            categoria = self.db.query(Categoria).filter(Categoria.id_categoria == id_cat).first()
            if not categoria:
                raise ValueError("La categoría especificada no existe.")
        for key, value in kwargs.items():
            if hasattr(producto, key):
                setattr(producto, key, value)
            else:
                raise ValueError(f"El campo '{key}' no existe en Producto")

        self.db.commit()
        self.db.refresh(producto)
        return producto

    def actualizar_stock(self, id_producto: UUID, nuevo_stock: int) -> Optional[Producto]:
        """Atajo para actualizar solo el stock."""
        return self.actualizar_producto(id_producto, stock=nuevo_stock)

    def eliminar_producto(self, id_producto: UUID) -> bool:
        """
        Elimina un producto por su UUID.
        Retorna True si se eliminó, False si no existía.
        """
        producto = self.obtener_producto(id_producto)
        if not producto:
            return False
        self.db.delete(producto)
        self.db.commit()
        return True

    def contar_productos(self) -> int:
        return self.db.query(Producto).count()