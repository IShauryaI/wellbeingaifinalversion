"""The recommendation service. Tokens are issued by the accounts service and checked here."""

import os
from typing import Annotated, Literal

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.recommender import Recommender, get_recommender

NOTICE = (
    "This is a student project, not medical advice. It shows what other patients reported. "
    "Ask a doctor or pharmacist before you take, change or stop any medicine."
)
URGENT_NOTICE = "This may be an emergency. Call your local emergency number or go to the nearest emergency room now."

app = FastAPI(title="Wellbeing recommender", version="2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("ALLOWED_ORIGINS", "http://localhost:8080,http://localhost:5173").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
bearer = HTTPBearer(auto_error=False)


class User(BaseModel):
    id: str
    role: Literal["patient", "pharma_rep"]


class Request(BaseModel):
    symptoms: str = Field(min_length=3, max_length=2000)
    allergies: str = Field(default="", max_length=500)


class Medicine(BaseModel):
    name: str
    reviews: int
    average_rating: float
    satisfied_percent: int


class Condition(BaseModel):
    condition: str
    medicines: list[Medicine]


class Suggestions(BaseModel):
    urgent: bool
    conditions: list[Condition]
    notice: str


def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> User:
    refused = HTTPException(status.HTTP_401_UNAUTHORIZED, "Please log in again.", {"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise refused
    try:
        claims = jwt.decode(credentials.credentials, os.environ["JWT_SECRET"], algorithms=["HS256"], options={"require": ["exp", "sub"]})
        return User(id=claims["sub"], role=claims["role"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise refused from None


def only(role: str):
    def check(user: Annotated[User, Depends(current_user)]) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Your account cannot use this.")
        return user

    return check


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/suggest")
def suggest(
    request: Request,
    user: Annotated[User, Depends(only("patient"))],
    recommender: Annotated[Recommender, Depends(get_recommender)],
) -> Suggestions:
    result = recommender.suggest(request.symptoms, request.allergies)
    return Suggestions(**result, notice=URGENT_NOTICE if result["urgent"] else NOTICE)
