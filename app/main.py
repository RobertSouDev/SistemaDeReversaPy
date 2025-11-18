from fastapi import FastAPI
from .services.database import engine, Base
from .routes import router
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware


load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Meeting Room Reservation System",
    description="API for managing meeting room reservations with full CRUD capabilities and conflict validation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],

)


app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Meeting Room Reservation System is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

