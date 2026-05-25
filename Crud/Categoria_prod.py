"""
Modelo con las operaciones CRUD de Categorias 
"""

from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from Entidades.Categoria import Categoria


class CategoriaCRUD:
    def __init__(self, db: Session):
        self.db = db

    def crear_categoria(
        self, nombre_categoria: str, descripcion: str = None
    ) -> Categoria:
        """
        Crea una categoría con validaciones.
        """
        if not nombre_categoria or len(nombre_categoria.strip()) == 0:
            raise ValueError("El nombre de la categoría es obligatorio.")
        if len(nombre_categoria) > 50: 
            raise ValueError("El nombre no puede exceder 50 caracteres.")

        if self.obtener_categoria_por_nombre(nombre_categoria):
            raise ValueError("Ya existe una categoría con ese nombre")

        if descripcion and descripcion.strip():
            descripcion_normalizada = descripcion.strip()
        else:
            descripcion_normalizada = None

        categoria = Categoria(
            nombre_categoria=nombre_categoria.strip(),
            descripcion=descripcion_normalizada,
        )
        self.db.add(categoria)
        self.db.commit()
        self.db.refresh(categoria)
        return categoria

    def contar_categorias(self) -> int:
        return self.db.query(Categoria).count()

    def obtener_categoria(self, id_categoria: UUID) -> Optional[Categoria]:
        return (
            self.db.query(Categoria)
            .filter(Categoria.id_categoria == id_categoria)
            .first()
        )

    def obtener_categoria_por_nombre(
        self, nombre_categoria: str
    ) -> Optional[Categoria]:
        return (
            self.db.query(Categoria)
            .filter(Categoria.nombre_categoria == nombre_categoria.strip())
            .first()
        )

    def obtener_categorias(self, skip: int = 0, limit: int = 100) -> List[Categoria]:
        return self.db.query(Categoria).offset(skip).limit(limit).all()

    def actualizar_categoria(
        self, id_categoria: UUID, **kwargs
    ) -> Optional[Categoria]:
        """
        Actualiza solo los campos permitidos: nombre_categoria y descripcion.
        """
        categoria = self.obtener_categoria(id_categoria)
        if not categoria:
            return None
        permitidos = {"nombre_categoria", "descripcion"}
        datos_actualizar = {k: v for k, v in kwargs.items() if k in permitidos}

        if "nombre_categoria" in datos_actualizar:
            nombre = datos_actualizar.pop("nombre_categoria")
            if not nombre or len(nombre.strip()) == 0:
                raise ValueError("El nombre de la categoría es obligatorio.")
            if len(nombre) > 50:
                raise ValueError("El nombre no puede exceder 50 caracteres.")
            nombre = nombre.strip()

            categoria_existente = self.obtener_categoria_por_nombre(nombre)
            if categoria_existente and categoria_existente.id_categoria != id_categoria:
                raise ValueError("Ya existe una categoría con ese nombre.")
            datos_actualizar["nombre_categoria"] = nombre

        if "descripcion" in datos_actualizar:
            desc = datos_actualizar["descripcion"]
            if desc and desc.strip():
                datos_actualizar["descripcion"] = desc.strip()
            else:
                datos_actualizar["descripcion"] = None

        for key, value in datos_actualizar.items():
            setattr(categoria, key, value)

        self.db.commit()
        self.db.refresh(categoria)
        return categoria

    def eliminar_categoria(self, id_categoria: UUID) -> bool:
        """
        Elimina una categoría por su UUID.
        Como el modelo tiene cascade='all, delete-orphan' en la relación productos,
        al borrar la categoría se borrarán también todos sus productos asociados.
        Retorna True si se eliminó, False si no existía.
        """
        categoria = self.obtener_categoria(id_categoria)
        if not categoria:
            return False
        self.db.delete(categoria)
        self.db.commit()
        return True