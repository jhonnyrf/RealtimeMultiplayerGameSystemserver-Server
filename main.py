from fastapi import FastAPI
from src.controllers.game_controller import router as rest_router
from fastapi.middleware.cors import CORSMiddleware

from dotenv import load_dotenv
import os

load_dotenv()

CORS_ORIGIN = os.getenv("CORS_ORIGIN")
origins = [
    CORS_ORIGIN,
]
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#Routes
app.include_router(rest_router)
