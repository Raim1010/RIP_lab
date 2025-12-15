import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from controllers import car
from controllers import websocket
from controllers import auth
from database.engine import init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Application startup: Initializing database...")
    await init_db()
    yield
    logging.info("Application shutdown.")

app = FastAPI(
    title="Car Dealership API",
    lifespan=lifespan
)

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(car.router)
app.include_router(websocket.router)
app.include_router(auth.router)