from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal
from app.models import MenuItem

ITEMS = [
    ("Nasi Lemak", "Coconut rice with sambal, egg and anchovies", "8.50", "main"),
    ("Chicken Rice", "Steamed chicken with fragrant rice", "9.00", "main"),
    ("Mee Goreng", "Spicy fried noodles", "8.00", "main"),
    ("Roti Canai", "Flatbread with dhal curry", "3.50", "main"),
    ("Teh Tarik", "Pulled milk tea", "3.00", "drink"),
    ("Milo Ais", "Iced chocolate malt drink", "3.50", "drink"),
    ("Cendol", "Shaved ice with palm sugar and coconut milk", "5.00", "dessert"),
    ("Kuih Lapis", "Layered steamed cake", "2.50", "dessert"),
]

with SessionLocal() as db:
    if db.scalar(select(MenuItem.id).limit(1)):
        print("Menu already has items, nothing added")
    else:
        for name, description, price, category in ITEMS:
            db.add(MenuItem(name=name, description=description, price=Decimal(price), category=category))
        db.commit()
        print(f"Added {len(ITEMS)} menu items")
