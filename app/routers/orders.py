from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MenuItem, Order, OrderItem, User
from app.routers.auth import get_current_user, require_admin
from app.schemas import OrderCreate, OrderOut, OrderStatusUpdate

router = APIRouter(prefix="/orders", tags=["orders"])

ALLOWED = {"pending": {"preparing", "cancelled"}, "preparing": {"delivered"}}


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ids = [line.menu_item_id for line in data.items]
    if len(ids) != len(set(ids)):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Duplicate menu item in order")
    menu = {m.id: m for m in db.scalars(select(MenuItem).where(MenuItem.id.in_(ids)))}

    items, total = [], 0
    for line in data.items:
        menu_item = menu.get(line.menu_item_id)
        if menu_item is None or not menu_item.is_available:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Menu item {line.menu_item_id} is not available")
        items.append(OrderItem(menu_item_id=menu_item.id, quantity=line.quantity, unit_price=menu_item.price))
        total += menu_item.price * line.quantity

    order = Order(user_id=user.id, total=total, items=items)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("/me", response_model=list[OrderOut])
def my_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc())).all()


@router.get("", response_model=list[OrderOut])
def list_orders(
    status_filter: str | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    query = select(Order).order_by(Order.created_at.desc())
    if status_filter:
        query = query.where(Order.status == status_filter)
    return db.scalars(query).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, order_id)
    if order is None or (order.user_id != user.id and user.role != "admin"):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
    return order


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_status(
    order_id: int, data: OrderStatusUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)
):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
    if data.status not in ALLOWED.get(order.status, set()):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Cannot change status from {order.status} to {data.status}")
    order.status = data.status
    db.commit()
    db.refresh(order)
    return order
