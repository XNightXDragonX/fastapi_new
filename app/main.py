import time
import logging
from fastapi import FastAPI, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app import schemas, auth, crud
from app.database import engine, get_db
from app.auth import get_current_user, check_user_permissions, check_ad_ownership
from app.models import Base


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

app = FastAPI(title='Advertisement Service', version='2.0.0')


@app.post('/login', response_model=schemas.Token)
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, login_data.username)
    if not user or not auth.verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Неверное имя пользователя или пароль',
            headers={'WWW-Authenticate': 'Bearer'}
        )
        
    access_token = auth.create_access_token(data={'sub': user.username})
    return {'access_token': access_token, 'token_type': 'bearer'}
    
    
@app.post('/user', response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(status_code=400, detail='Данное имя пользоваеля уже используется')
    return crud.create_user(db=db, user=user)


@app.post('/user/{user_id}', response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail='Пользователя с таким ID не существует')
    return db_user


@app.patch('/user/{user_id}', response_model=schemas.User)
def update_user(
    user_id: int,
    user: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    if not check_user_permissions(current_user, user_id):
        raise HTTPException(status_code=403, detail='У вас недостаточно прав!')
    
    db_user = crud.update_user(db, user_id=user_id, update_user=user)
    if db_user is None:
        raise HTTPException(status_code=404, detail='Пользователь не найден')
    return db_user


@app.delete('/user/{user_id}')
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    if not check_user_permissions(current_user, user_id):
        raise HTTPException(status_code=403, detail='У вас недостаточно прав!')
    
    success = crud.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail='Пользователь не найден')
    return {'message': 'Пользователь успешно удалён!'}
        

@app.get('/advertisement/{advertisement_id}', response_model=schemas.Advertisement)
def read_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    db_advertisement = crud.get_advertisement(db, advertisement_id=advertisement_id)
    if db_advertisement is None:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    return db_advertisement


@app.get('/advertisement', response_model=List[schemas.Advertisement])
def search_advertisements(
    search: Optional[str] = Query(None, description='Поиск по названию и описанию'),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return crud.get_advertisements(db, skip=skip, limit=limit, search=search)


@app.post('/advertisement', response_model=schemas.Advertisement)
def create_advertisement_endpoint(
    advertisement: schemas.AdvertisementCreate, 
    db: Session = Depends(get_db),
    current_user: schemas.User =Depends(get_current_user)
):
    return crud.create_advertisement(db=db, advertisement=advertisement, author_id=current_user.id)


@app.patch('/advertisement/{advertisement_id}', response_model=schemas.Advertisement)
def update_advertisement_endpoint(
    advertisement_id: int, 
    advertisement: schemas.AdvertisementUpdate, 
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    db_advertisement = crud.get_advertisement(db, advertisement_id=advertisement_id)
    if db_advertisement is None:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    
    if not check_ad_ownership(current_user, db_advertisement.author_id):
        raise HTTPException(status_code=403, detail='У вас недостаточно прав')
    
    return crud.update_advertisement(db, advertisement_id=advertisement_id, advertisement=advertisement)


@app.delete('/advertisemt/{advertisement_id}')
def delete_advertisement_endpoint(
    advertisement_id: int, 
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    db_advertisement = crud.get_advertisement(db, advertisement_id=advertisement_id)
    if db_advertisement is None:
        raise HTTPException(status_code=404, detail='Объявлени не найдено')
    
    if not check_ad_ownership(current_user, db_advertisement.author_id):
        raise HTTPException(status_code=403, detail='У вас недостаточно прав')
    
    success = crud.delete_advertisement(db, advertisement_id=advertisement_id)
    if not success:
        raise HTTPException(status_code=404, detail='Объявление не найдено')
    return {'message': 'Объявление успешно удалено!'}


@app.get('/')
def root():
    return {'message': 'Сервис объявлений работает'}