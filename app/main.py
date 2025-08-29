import time
import logging
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import engine, get_db
from app.models import Base
from app.schemas import Advertisement, AdvertisementCreate, AdvertisementUpdate
from app.crud import (
    get_advertisement, get_advertisements,
    create_advertisement, update_advertisement, delete_advertisement
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def wait_for_db():
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            with engine.connect() as conn:
                logger.info('Соединение с базой данных установлено')
                return True
        except Exception as e:
            logger.warning(f'База данных ещё не готова (попытка {attempt + 1}/{max_retries}): {e})')
            time.sleep(retry_delay)
    
    logger.error('Спустя множество попыток, не удалось подключиться к базе данных.')
    return False

if wait_for_db():
    Base.metadata.create_all(bind=engine)
    logger.info('Таблицы созданы успешно')
else:
    logger.error('Не удалось создать таблицы - база данных не доступна')

app = FastAPI(title='Advertisement Service', version='1.0.0')


@app.get('/advertisement/{advertisement_id}', response_model=Advertisement)
def read_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    db_advertisement = get_advertisement(db, advertisement_id=advertisement_id)
    if db_advertisement is None:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    return db_advertisement


@app.get('/advertisement', response_model=List[Advertisement])
def search_advertisements(
    search: Optional[str] = Query(None, description='Поиск по названию, описанию или автору'),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return get_advertisements(db, skip=skip, limit=limit, search=search)


@app.post('/advertisement', response_model=Advertisement)
def create_advertisement_endpoint(advertisement: AdvertisementCreate, db: Session = Depends(get_db)):
    return create_advertisement(db=db, advertisement=advertisement)


@app.patch('/advertisement/{advertisement_id}', response_model=Advertisement)
def update_advertisement_endpoint(advertisement_id: int, advertisement: AdvertisementUpdate, db: Session = Depends(get_db)):
    db_advertisement = update_advertisement(db, advertisement_id=advertisement_id, advertisement=advertisement)
    if db_advertisement is None:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    return db_advertisement


@app.delete('/advertisemt/{advertisement_id}')
def delete_advertisement_endpoint(advertisement_id: int, db: Session = Depends(get_db)):
    success = delete_advertisement(db, advertisement_id=advertisement_id)
    if not success:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    return {'message': 'Объявление успешно удалено'}


@app.get('/')
def root():
    return {'message': 'Advertisement Service is running'}