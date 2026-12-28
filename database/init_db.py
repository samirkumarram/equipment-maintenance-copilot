from database import models  # noqa: F401
from database.session import Base, engine


def create_tables() -> None:
    """Create all tables registered with SQLAlchemy metadata."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")


if __name__ == "__main__":
    create_tables()
