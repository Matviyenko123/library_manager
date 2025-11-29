from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Annotated, Dict, List


app = FastAPI()

class Book(BaseModel):
    title:Annotated[str,Field(min_length=1,max_length=100)]
    author:str = Field(min_length=3, max_length=30,pattern=r'^[A-Za-az\'\-\s]+$')
    pages:int = Field(ge=10, le=5000)


library:Dict[str, List[Book]] ={}

@app.post("/books/")
def create_book(new_book:Book):
    if new_book.author not in library:
        library[new_book.author] = []

    for existing_book in library[new_book.author]:
        if existing_book.title == new_book.title:
            return {"Message":"This book with this title already exists in this authors list"}
    library[new_book.author].append(new_book)
    return {"Message": "Book has been added"}


@app.get("/books/")
def get_books():
    return {"Books":library}

@app.get("/books/{author}/")
def get_books_by_author(author:str):
    if author not in library:
        return {"Message": "Author not found"}
    else:
        return{"Author":author, "Books":library[author]}

@app.delete("/book-delete/")
def delete_book(author:str,title:str):
    if author not in library:
        return {"Message": "Author not found"}
    for existing_book in library[author]:
        if existing_book.title == title:
            library[author].remove(existing_book)
            return {"Message": "Book deleted"}
    return {"Message": "Book not found"}

@app.patch("/book-update/")
def update_book(updated_book:Book):
    if updated_book.author not in library:
        return {"Message": "Author not found"}
    for existing_book in library[updated_book.author]:
        if existing_book.title == updated_book.title:
            existing_book.pages = updated_book.pages
            return {"Message": "Book updated"}
    return {"Message": "Book not found"}


#python -m uvicorn main_base:app --reload