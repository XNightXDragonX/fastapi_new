from sqlalchemy import or_
from sqlalchemy.orm import Session
from app import models, schemas
from app.auth import get_password_hash


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_users(db:Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

    
def create_user(db: Session, user_create: schemas.UserCreate):
    hashed_password = get_password_hash(user_create.password)
    db_user = models.User(
        username=user_create.username,
        email=user_create.email,
        password_hash=hashed_password,
        role=user_create.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_create: schemas.UserUpdate, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        update_data = update_user.model_dump(exclude_unset=True)
        if 'password' in update_data:
            update_data['password_hash'] = get_password_hash(update_data.pop('password'))
        for field, value in update_data.items():
            setattr(db_user, field, value)
        db.commit()
        db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False


def get_advertisement(db: Session, advertisement_id: int):
    return db.query(models.Advertisement).filter(models.Advertisement.id == advertisement_id).first()


def get_advertisements(db: Session, skip: int = 0, limit: int = 100, search: str = None):
    query = db.query(models.Advertisement)
    
    if search:
        search_filter = or_(
            models.Advertisement.title.ilike(f'%{search}%'),
            models.Advertisement.description.ilike(f'%{search}%'),
        )
        query = query.filter(search_filter)
        
    return query.offset(skip).limit(limit).all()


def create_advertisement(db: Session, advertisement: schemas.AdvertisementCreate, author_id: int):
    db_advertisement = models.Advertisement(
        title=advertisement.title,
        description=advertisement.description,
        price=advertisement.price,
        author_id=author_id
    )   
    db.add(db_advertisement)
    db.commit()
    db.refresh(db_advertisement)
    return db_advertisement


def update_advertisement(db: Session, advertisement: schemas.AdvertisementUpdate, advertisement_id: int):
    db_advertisement = db.query(models.Advertisement).filter(models.Advertisement.id == advertisement_id).first()
    if db_advertisement:
        update_data = advertisement.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_advertisement, field, value)
        db.commit()
        db.refresh(db_advertisement)
    return db_advertisement


def delete_advertisement(db: Session, advertisement_id: int):
    db_advertisement = db.query(models.Advertisement).filter(models.Advertisement.id == advertisement_id).first()
    if db_advertisement:
        db.delete(db_advertisement)
        db.commit()
        return True 
    return False   