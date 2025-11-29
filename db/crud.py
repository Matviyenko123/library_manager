# скрипт crud.py для взаємодії з даними в базі
from sqlalchemy.orm import Session
from . import models, schemas

# Ф-ція, яка повертає конкретного автора з БД (по його id)
def read_author(db: Session, author_id: int):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    return author

# Ф-ція, яка повертає всіх авторів
def read_authors(db: Session):
    authors = db.query(models.Author).all()
    return authors

# Ф-ція, яка додає нового автора в базу даних
def create_author(db: Session, new_author: schemas.AuthorClient):
    db_author = models.Author(name = new_author.name)
    db.add(db_author)          # додаємо екземпляр db_author в БД
    db.commit()                # фіксуємо зміни в БД
    db.refresh(db_author)      # підтягуємо нові дані екземпляра db_author
    return db_author

# Ф-ція, яка видаляє конкретного автора з БД (по його id)
def delete_author(db: Session, author_id: int):
    db_author = db.query(models.Author).filter(models.Author.id == author_id).first()
    
    if db_author is None:
        return {"message": "Author was not found"}

    for book in db_author.books:
        db.delete(book)

    db.delete(db_author)
    db.commit()  
    return {"message": "Author was deleted successfully"}

def read_books(db: Session):
    books = db.query(models.Book).all()
    return books

def create_book_for_author(db: Session, author_id: int, book_data: schemas.BookClient):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if author is None:
        return {"message": "Author not found"}

    db_book = models.Book( title=book_data.title, pages=book_data.pages, author_id=author_id)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = (db.query(models.Book).filter(models.Book.id == book_id).first())

    if db_book is None:
        return {"message": "Book not found or does not belong to this author"}

    db.delete(db_book)
    db.commit()
    return {"message": "Book was deleted successfully"}