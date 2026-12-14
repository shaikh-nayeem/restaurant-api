from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MenuItem, User
from app.routers.auth import require_admin
from app.schemas import MenuItemCreate, MenuItemOut, MenuItemUpdate

router = APIRouter(prefix="/menu", tags=["menu"])


def get_item_or_404(item_id: int, db: Session) -> MenuItem:
    item = db.get(MenuItem, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu item not found")
    return item


@router.get("", response_model=list[MenuItemOut])
def list_menu(
    search: str | None = None,
    category: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(MenuItem)
    if search:
        query = query.where(MenuItem.name.ilike(f"%{search}%"))
    if category:
        query = query.where(MenuItem.category == category)
    return db.scalars(query.order_by(MenuItem.id).limit(limit).offset(offset)).all()


@router.get("/{item_id}", response_model=MenuItemOut)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    return get_item_or_404(item_id, db)


@router.post("", response_model=MenuItemOut, status_code=status.HTTP_201_CREATED)
def create_menu_item(data: MenuItemCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    item = MenuItem(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=MenuItemOut)
def update_menu_item(
    item_id: int, data: MenuItemUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)
):
    item = get_item_or_404(item_id, db)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu_item(item_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    item = get_item_or_404(item_id, db)
    try:
        db.delete(item)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Item has orders; set is_available to false instead")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
