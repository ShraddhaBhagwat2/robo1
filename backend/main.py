from fastapi import FastAPI
from APi.machine_Activation import router as activation_router
from APi.stock import router as stock_router
from APi.operations import router as operations_router
from models import Base
from database import engine
import uvicorn

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(activation_router)
app.include_router(stock_router)
app.include_router(operations_router)

if __name__=="__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)