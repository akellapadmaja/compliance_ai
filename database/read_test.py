from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Framework

db = SessionLocal()

result = db.execute(select(Framework))
frameworks = result.scalars().all()

for framework in frameworks:
    print(
        framework.id,
        framework.name,
        framework.version,
        framework.status
    )

db.close()
