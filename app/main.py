from fastapi import FastAPI

from app.api.v1.router import router as ap_v1_router

app = FastAPI()


app.include_router(ap_v1_router, prefix='/api/v1')
