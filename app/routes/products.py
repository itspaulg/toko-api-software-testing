from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=schemas.ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_product(db, payload)


@router.get("/", response_model=list[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)):
    return product_service.list_products(db)


@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    try:
        return product_service.get_product(db, product_id)
    except product_service.ProductNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{product_id}/stock", response_model=schemas.ProductOut)
def adjust_stock(product_id: int, delta: int, db: Session = Depends(get_db)):
    try:
        return product_service.update_stock(db, product_id, delta)
    except product_service.ProductNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
