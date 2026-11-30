from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from backend.api.routes import router as api_router

load_dotenv ( )

app = FastAPI (
    title = "Liga MX Intelligent Match Analysis Assistant",
    description = "Multi-agent football match prediction and explanation system powered by Logistic Regression and OpenRouter.",
    version = "1.0.0"
)

# Enable CORS for local React development server
app.add_middleware (
    CORSMiddleware,
    allow_origins = [ "http://localhost:5173", "http://localhost:3000" ],
    allow_credentials = True,
    allow_methods = [ "*" ],
    allow_headers = [ "*" ]
)

app.include_router ( api_router )