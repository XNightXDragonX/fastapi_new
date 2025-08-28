from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models import Advertisement
from app.schemas import AdvertisementCreate, AdvertisementUpdate


def get_advertisement(db: Session, advertisement_id: int):
    return db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()


def get_advertisements(db: Session, skip: int = 0, limit: int = 100, search: str = None):
    query = db.query(Advertisement)
    
    if search:
        search_filter = or_(
            Advertisement.title.ilike(f'%{search}%'),
            Advertisement.description.ilike(f'%{search}%'),
            Advertisement.author.ilike(f'%{search}%')
        )
        query = query.filter(search_filter)
        
    return query.offset(skip).limit(limit).all()


def create_advertisement(db: Session, advertisement: AdvertisementCreate):
    db_advertisement = Advertisement(
        title=advertisement.title,
        description=advertisement.description,
        price=advertisement.price,
        author=advertisement.author
    )
    db.add(db_advertisement)
    db.commit()
    db.refresh(db_advertisement)
    return db_advertisement


def update_advertisement(db: Session, advertisement_id: int, advertisement: AdvertisementUpdate):
    db_advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if db_advertisement:
        update_data = advertisement.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_advertisement, field, value)
        db.commit()
        db.refresh(db_advertisement)
    return db_advertisement


def delete_advertisement(db: Session, advertisement_id: int):
    db_advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if db_advertisement:
        db.delete(db_advertisement)
        db.commit()
        return True 
    return False   