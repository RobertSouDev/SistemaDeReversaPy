from fastapi import FastAPI
from .services.database import engine, Base
from .routes import router
import os
from dotenv import load_dotenv

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Reserva de Salas de Reuniões",
    description="API para gerenciamento de reservas de salas de reuniões com funcionalidades completas de CRUD e validações de conflito de horários",
    version="1.0.0"
)

app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Sistema de Reserva de Salas de Reuniões está rodando!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

