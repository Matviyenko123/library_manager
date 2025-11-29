from fastapi import Depends, FastAPI, HTTPException,Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from sqlalchemy.orm import Session

from db import crud,models,schemas
from db.database import SessionLocal,engine

from starlette.templating import Jinja2Templates

from starlette.requests import Request

import uvicorn
models.Base.metadata.create_all(bind=engine)

app =FastAPI()


app.mount("/static",StaticFiles(directory="static"),name="static")

templaters = Jinja2Templates(directory="templates")


def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def get_authors(request:Request,db:Session=Depends(get_db)):
    return templaters.TemplateResponse("authors.html",
                                       {"request":request,
                                       "authors":crud.read_authors(db)})

@app.post("/authors/",response_model=schemas.AuthorDB)
def create_author(author:schemas.AuthorClient,db:Session=Depends(get_db)):
    return crud.create_author(db=db,new_author=author)

@app.get("/books")
def get_books(request:Request,db:Session=Depends(get_db)):
    return templaters.TemplateResponse("books.html",
                                       {"request":request,
                                       "books":crud.read_books(db)})

@app.get("/add_author")
def add_author(request:Request):
    return templaters.TemplateResponse("add_author.html",
                                       {"request":request})

@app.post("/add_author")
def create_author(request:Request, name=Form(...),db:Session=Depends(get_db)):
    new_author = schemas.AuthorClient(name=name)
    crud.create_author(db = db,new_author=new_author)
    return templaters.TemplateResponse("authors.html",
                                    {"request":request,
                                    "authors":crud.read_authors(db)})

@app.get("/add_book")
def add_book(request:Request):
    return templaters.TemplateResponse("add_book.html",
                                       {"request":request})

@app.post("/add_book")
def create_book(request:Request, name=Form(...),author_id=Form(...),pages=Form(...),db:Session=Depends(get_db)):
    new_book = schemas.BookClient(title=name,pages=pages)
    crud.create_book_for_author(db = db,author_id=author_id,book_data=new_book)
    return templaters.TemplateResponse("books.html",
                                    {"request":request,
                                    "books":crud.read_books(db)})


@app.get("/delete_author")
def delete_author(request:Request):
    return templaters.TemplateResponse("del_author.html",
                                       {"request":request})

@app.post("/delete_author")
def delete_author(request:Request,author_id=Form(...),db:Session=Depends(get_db)):
    crud.delete_author(db = db,author_id=author_id)
    return templaters.TemplateResponse("authors.html",
                                    {"request":request,
                                    "authors":crud.read_authors(db)})

@app.post("/delete-author/{author_id}")
def delete_author(request:Request,author_id:int,db:Session=Depends(get_db)):
    crud.delete_author(db = db,author_id=author_id)
    return RedirectResponse(url="/",status_code=303)


@app.get("/delete_book")
def delete_book(request:Request):
    return templaters.TemplateResponse("book.html",
                                       {"request":request})

@app.post("/delete_book")
def delete_book(request:Request,author_id=Form(...),book_id=Form(...),db:Session=Depends(get_db)):
    crud.delete_book(db = db,book_id=book_id)
    return templaters.TemplateResponse("books.html",
                                    {"request":request,
                                    "books":crud.read_books(db)})

@app.post("/delete-book/{book_id}")
def delete_book(request:Request,book_id:int,db:Session=Depends(get_db)):
    crud.delete_book(db = db,book_id=book_id)
    return RedirectResponse(url="/books/",status_code=303)



uvicorn.run(app,port=1234)
