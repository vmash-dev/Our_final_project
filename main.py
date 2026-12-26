from fastapi import FastAPI
from api_router import api_router
#from storage import Base, engine

#Base.metadata.create_all(bind=engine)

app = FastAPI(
    title='Турагенство "Кредитный рай"'
)

app.include_router(api_router, tags=['TOURS'])
