"""
auth.py routes — Register & Login for NGO and Restaurant
POST /auth/register/ngo
POST /auth/register/restaurant
POST /auth/login
GET  /auth/me
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.database import get_db
from app.models import User
from app.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


# ─── Request / Response schemas ──────────────────────────────────────────────

class NGORegister(BaseModel):
    name:           str
    email:          str
    phone:          Optional[str] = None
    password:       str
    ngo_reg_number: str           # Unique govt-issued NGO registration number

class RestaurantRegister(BaseModel):
    name:          str
    email:         str
    phone:         Optional[str] = None
    password:      str
    fssai_number:  str            # FSSAI licence number

class LoginRequest(BaseModel):
    email:    str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user_id:      int
    name:         str
    role:         str
    ngo_reg_number: Optional[str] = None
    fssai_number:   Optional[str] = None


# ─── NGO Registration ─────────────────────────────────────────────────────────

@router.post("/register/ngo", response_model=TokenOut, status_code=201)
def register_ngo(payload: NGORegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(409, "Email already registered")

    if db.query(User).filter(User.ngo_reg_number == payload.ngo_reg_number).first():
        raise HTTPException(409, "NGO registration number already used")

    # Basic format check — Indian NGO reg numbers are alphanumeric
    reg = payload.ngo_reg_number.strip().upper()
    if len(reg) < 5:
        raise HTTPException(422, "NGO registration number seems too short")

    user = User(
        name=payload.name,
        email=payload.email.lower().strip(),
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role="ngo",
        ngo_reg_number=reg,
        is_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return TokenOut(
        access_token=token,
        user_id=user.id,
        name=user.name,
        role=user.role,
        ngo_reg_number=user.ngo_reg_number,
    )


# ─── Restaurant Registration ──────────────────────────────────────────────────

@router.post("/register/restaurant", response_model=TokenOut, status_code=201)
def register_restaurant(payload: RestaurantRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(409, "Email already registered")

    if db.query(User).filter(User.fssai_number == payload.fssai_number).first():
        raise HTTPException(409, "FSSAI number already registered")

    # FSSAI numbers are 14 digits
    fssai = payload.fssai_number.strip().replace(" ", "")
    if not fssai.isdigit() or len(fssai) != 14:
        raise HTTPException(422, "FSSAI number must be exactly 14 digits")

    user = User(
        name=payload.name,
        email=payload.email.lower().strip(),
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role="restaurant",
        fssai_number=fssai,
        is_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return TokenOut(
        access_token=token,
        user_id=user.id,
        name=user.name,
        role=user.role,
        fssai_number=user.fssai_number,
    )


# ─── Login (both roles use same endpoint) ────────────────────────────────────

@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    token = create_access_token(user.id, user.role)
    return TokenOut(
        access_token=token,
        user_id=user.id,
        name=user.name,
        role=user.role,
        ngo_reg_number=user.ngo_reg_number,
        fssai_number=user.fssai_number,
    )


# ─── Me (protected) ──────────────────────────────────────────────────────────

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id":             current_user.id,
        "name":           current_user.name,
        "email":          current_user.email,
        "role":           current_user.role,
        "ngo_reg_number": current_user.ngo_reg_number,
        "fssai_number":   current_user.fssai_number,
        "is_verified":    current_user.is_verified,
        "created_at":     current_user.created_at,
    }
