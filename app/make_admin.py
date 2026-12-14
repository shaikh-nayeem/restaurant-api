import sys

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User

email = sys.argv[1].lower()
with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        print("User not found")
    else:
        user.role = "admin"
        db.commit()
        print("Done")
