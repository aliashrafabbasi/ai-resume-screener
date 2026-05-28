from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from routes.resume import router

app = FastAPI(
    title="AI Resume Screener"
)

app.include_router(router)

@app.get("/")
def home():

    return {
        "message":
        "AI Resume Screener Running"
    }