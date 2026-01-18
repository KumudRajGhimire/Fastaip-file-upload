from fastapi import FastAPI, Depends, UploadFile, HTTPException, File, status
from sqlalchemy.orm import Session
from uuid import uuid4
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine, get_db
from . import schemas
from .models import User

app = FastAPI()
Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads/profile_pics")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name = "uploads")

DEFAULT_PIC_URL = "/uploads/defaults/default.png"


def delete_pic(image_url: str):
    if not image_url:
        return
    if image_url == DEFAULT_PIC_URL:
        return
    
    file_path = Path(image_url.lstrip("/"))

    try:
        file_path = file_path.resolve()

        if UPLOAD_DIR.resolve() not in file_path.parents:
            return
    except Exception:
        return 
    
    if file_path.exists():
        file_path.unlink()

        



@app.get("/")
def read_root():
    return {"Hello": "World"}



@app.post("/user", response_model= schemas.UserOut)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    user = User(name = payload.name, profile_url = DEFAULT_PIC_URL)
    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@app.post("/user/{user_id}/profile", response_model=schemas.UserOut)
async def upload_profile(user_id: int, pic: UploadFile = File(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = f"user with {user_id} not found")
    

    delete_pic(user.profile_url)

    content = await pic.read()
    ext = pic.filename.split(".")[-1]
    filename = f"{uuid4()}.{ext}"
    filepath = UPLOAD_DIR/filename

    with open(filepath, "wb") as f:
        f.write(content)
    
    user.profile_url = f"/uploads/profile_pics/{filename}"
    db.commit()
    db.refresh(user)

    return user

@app.get("/user/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = f"user with {user_id} doesnt exist")

    return user

@app.delete("/user/{user_id}/profile", response_model=schemas.UserOut)
def delete_profile_pic(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = f"User doesnt exist")
    
    delete_pic(user.profile_url)
    user.profile_url = DEFAULT_PIC_URL
    db.commit()
    db.refresh(user)

    return user

