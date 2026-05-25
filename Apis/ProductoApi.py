"""
API de Productos - Endpoints para gestión de productos
"""

from typing import List
from uuid import UUID

from Crud.ProductoCRUD import ProductoCRUD
from database.config import get_db
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import (
    ProductoCreate,
    ProductoResponse,
    ProductoUpdate,
    ProductoListResponse,
)
from sqlalchemy.orm import Session

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/", response_model=ProductoListResponse)
async def obtener_productos(
    page: int = 1, size: int = 10, db: Session = Depends(get_db)
):
    """Obtener todos los productos con paginación."""
    try:
        producto_crud = ProductoCRUD(db)

        total_items = producto_crud.contar_productos()
        total_pages = (total_items + size - 1) // size if total_items > 0 else 1

        if page < 1:
            page = 1

        skip = (page - 1) * size
        productos = producto_crud.obtener_productos(skip=skip, limit=size)

        return ProductoListResponse(
            data=productos,
            totalPages=total_pages,
            currentPage=page,
            totalItems=total_items,
            size=size,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener productos: {str(e)}",
        )

@router.get("/{id_producto}", response_model=ProductoResponse)
async def obtener_producto(id_producto: UUID, db: Session = Depends(get_db)):
    """Obtener un producto por ID."""
    try:
        producto_crud = ProductoCRUD(db)
        producto = producto_crud.obtener_producto(id_producto)
        if not producto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado"
            )
        return producto
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener producto: {str(e)}",
        )

@router.get("/categoria/{id_categoria}", response_model=List[ProductoResponse])
async def obtener_productos_por_categoria(
    id_categoria: UUID, db: Session = Depends(get_db)
):
    """Obtener productos por categoría."""
    try:
        producto_crud = ProductoCRUD(db)
        productos = producto_crud.obtener_productos_por_categoria(id_categoria)
        return productos
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener productos por categoría: {str(e)}",
        )

@router.get("/buscar/{nombre_producto}", response_model=List[ProductoResponse])
async def buscar_productos_por_nombre(
    nombre_producto: str, db: Session = Depends(get_db)
):
    """Buscar productos por nombre (búsqueda parcial)."""
    try:
        producto_crud = ProductoCRUD(db)
        productos = producto_crud.buscar_productos_por_nombre(nombre_producto)
        return productos
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al buscar productos: {str(e)}",
        )

@router.post("/", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
async def crear_producto(producto_data: ProductoCreate, db: Session = Depends(get_db)):
    """Crear un nuevo producto."""
    try:
        producto_crud = ProductoCRUD(db)
        producto = producto_crud.crear_producto(
            nombre_producto=producto_data.nombre_producto,
            precio_producto=producto_data.precio_producto,
            stock=producto_data.stock,
            id_categoria=producto_data.id_categoria,
        )
        return producto
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear producto: {str(e)}",
        )


@router.put("/{id_producto}", response_model=ProductoResponse)
async def actualizar_producto(
    id_producto: UUID, producto_data: ProductoUpdate, db: Session = Depends(get_db)
):
    """Actualizar un producto existente."""
    try:
        producto_crud = ProductoCRUD(db)

        if not producto_crud.obtener_producto(id_producto):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado"
            )

        campos_actualizacion = producto_data.dict(exclude_unset=True)
        if not campos_actualizacion:

            producto_actualizado = producto_crud.obtener_producto(id_producto)
        else:
            producto_actualizado = producto_crud.actualizar_producto(
                id_producto, **campos_actualizacion
            )

        return producto_actualizado
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al actualizar producto: {str(e)}",
        )


@router.patch("/{id_producto}/stock", response_model=ProductoResponse)
async def actualizar_stock(
    id_producto: UUID, nuevo_stock: int, db: Session = Depends(get_db)
):
    """Actualizar el stock de un producto."""
    try:
        producto_crud = ProductoCRUD(db)

        if not producto_crud.obtener_producto(id_producto):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado"
            )

        if nuevo_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El stock no puede ser negativo",
            )

        producto_actualizado = producto_crud.actualizar_stock(id_producto, nuevo_stock)
        return producto_actualizado
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al actualizar stock: {str(e)}",
        )


@router.delete("/{id_producto}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_producto(id_producto: UUID, db: Session = Depends(get_db)):
    """Eliminar un producto por su ID."""
    try:
        producto_crud = ProductoCRUD(db)
        if not producto_crud.eliminar_producto(id_producto):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Producto no encontrado"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al eliminar producto: {str(e)}",
        )