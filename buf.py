# seed_library.py
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# --- Підключення до БД ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./library.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Моделі ---
class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    books = relationship("Book", backref="parent", cascade="all, delete-orphan")

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String, unique=True, nullable=False)
    pages = Column(Integer, nullable=True)
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)

# --- Початкові дані ---
SEED_DATA = [
    {
        "author": "Тарас Шевченко",
        "books": [
            {"title": "Кобзар", "pages": 400},
        ],
    },
    {
        "author": "Леся Українка",
        "books": [
            {"title": "Лісова пісня", "pages": 160},
        ],
    },
    {
        "author": "Іван Франко",
        "books": [
            {"title": "Захар Беркут", "pages": 220},
        ],
    },
    {
        "author": "Михайло Коцюбинський",
        "books": [
            {"title": "Тіні забутих предків", "pages": 180},
        ],
    },
    {
        "author": "Ліна Костенко",
        "books": [
            {"title": "Маруся Чурай", "pages": 240},
        ],
    },
]

def main():
    # Створюємо таблиці, якщо ще не створені
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        for entry in SEED_DATA:
            author_name = entry["author"].strip()
            # Знаходимо або створюємо автора
            author = session.query(Author).filter(Author.name == author_name).one_or_none()
            if author is None:
                author = Author(name=author_name)
                session.add(author)
                session.flush()  # отримати author.id

            # Додаємо книжки автора, якщо їх ще немає
            for b in entry["books"]:
                title = b["title"].strip()
                existing_book = session.query(Book).filter(Book.title == title).one_or_none()
                if existing_book is None:
                    session.add(Book(title=title, pages=b.get("pages"), author_id=author.id))

        session.commit()
        # Трохи виводу для перевірки
        authors = session.query(Author).all()
        print("✅ Додано/оновлено авторів та книжки:")
        for a in authors:
            print(f"- {a.name}: {[book.title for book in a.books]}")
    except Exception as e:
        session.rollback()
        print("❌ Помилка:", e)
    finally:
        session.close()

if __name__ == "__main__":
    main()
