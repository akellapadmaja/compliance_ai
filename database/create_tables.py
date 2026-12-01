from database.connection import Base, engine
from database.models import Framework

Base.metadata.create_all(engine)

print("Tables created successfully!")