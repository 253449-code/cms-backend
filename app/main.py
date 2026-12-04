from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, engine, get_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Simple CMS API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def commit_or_raise_conflict(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The requested change conflicts with a database constraint.",
        ) from exc


@app.post(
    "/api/v1/posts",
    response_model=schemas.PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    db_post = models.Post(**post.model_dump())
    db.add(db_post)
    commit_or_raise_conflict(db)
    db.refresh(db_post)
    return db_post


@app.get("/api/v1/posts", response_model=list[schemas.PostResponse])
def list_posts(db: Session = Depends(get_db)):
    return db.scalars(select(models.Post).order_by(models.Post.created_at.desc())).all()


@app.get("/api/v1/posts/{post_id}", response_model=schemas.PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    return post


@app.patch("/api/v1/posts/{post_id}", response_model=schemas.PostResponse)
def update_post(post_id: int, post_update: schemas.PostUpdate, db: Session = Depends(get_db)):
    post = db.get(models.Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")

    for field, value in post_update.model_dump(exclude_unset=True).items():
        setattr(post, field, value)

    commit_or_raise_conflict(db)
    db.refresh(post)
    return post


@app.delete("/api/v1/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    db.delete(post)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/api/v1/sections",
    response_model=schemas.SectionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_section(section: schemas.SectionCreate, db: Session = Depends(get_db)):
    db_section = models.Section(**section.model_dump())
    db.add(db_section)
    db.commit()
    db.refresh(db_section)
    return db_section


@app.get("/api/v1/sections", response_model=list[schemas.SectionResponse])
def list_sections(db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Section).order_by(models.Section.order, models.Section.id)
    ).all()


@app.get("/api/v1/sections/{section_id}", response_model=schemas.SectionResponse)
def get_section(section_id: int, db: Session = Depends(get_db)):
    section = db.get(models.Section, section_id)
    if section is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")
    return section


@app.patch("/api/v1/sections/{section_id}", response_model=schemas.SectionResponse)
def update_section(
    section_id: int,
    section_update: schemas.SectionUpdate,
    db: Session = Depends(get_db),
):
    section = db.get(models.Section, section_id)
    if section is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")

    for field, value in section_update.model_dump(exclude_unset=True).items():
        setattr(section, field, value)

    db.commit()
    db.refresh(section)
    return section


@app.delete("/api/v1/sections/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_section(section_id: int, db: Session = Depends(get_db)):
    section = db.get(models.Section, section_id)
    if section is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")
    db.delete(section)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
