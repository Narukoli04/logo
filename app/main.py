from __future__ import annotations
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from app.config import settings
from app.database import engine, Base, get_db
from app import models
from app.schemas import (
    UserCreate,
    UserOut,
    Token,
    OtpRequest,
    OtpVerify,
    ElectionCreate,
    ElectionOut,
    CandidateCreate,
    CandidateOut,
    VoteCreate,
    VoteOut,
    ResumeInput,
    ResumeOut,
)
from app.security import hash_password, verify_password, create_access_token, decode_token
from app.otp_service import issue_otp, verify_otp
from app.resume_service import generate_resume_markdown


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> models.User:
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user_id = int(payload["sub"])  # raises if non-int
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive user")
    return user


@app.post("/auth/register", response_model=UserOut)
def register_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    token = create_access_token(user.id)
    return Token(access_token=token)


@app.post("/auth/otp/request")
def request_otp(payload: OtpRequest, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    issue_otp(db, current_user, payload.purpose)
    return {"detail": "OTP issued"}


@app.post("/auth/otp/verify")
def verify_otp_endpoint(payload: OtpVerify, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    ok = verify_otp(db, current_user, payload.code, payload.purpose)
    if not ok:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    return {"detail": "OTP verified"}


@app.post("/elections", response_model=ElectionOut)
def create_election(payload: ElectionCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    election = models.Election(
        title=payload.title,
        description=payload.description,
        starts_at=payload.starts_at,
        ends_at=payload.ends_at,
    )
    db.add(election)
    db.commit()
    db.refresh(election)
    return election


@app.get("/elections", response_model=List[ElectionOut])
def list_elections(db: Session = Depends(get_db)):
    return db.query(models.Election).order_by(models.Election.created_at.desc()).all()


@app.post("/elections/{election_id}/candidates", response_model=CandidateOut)
def add_candidate(election_id: int, payload: CandidateCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    election = db.query(models.Election).filter(models.Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    candidate = models.Candidate(election_id=election_id, name=payload.name, bio=payload.bio)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@app.get("/elections/{election_id}/candidates", response_model=List[CandidateOut])
def list_candidates(election_id: int, db: Session = Depends(get_db)):
    return db.query(models.Candidate).filter(models.Candidate.election_id == election_id).all()


@app.post("/votes", response_model=VoteOut)
def cast_vote(payload: VoteCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    # require OTP verification per vote
    ok = verify_otp(db, current_user, payload.otp_code, purpose="vote")
    if not ok:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP for voting")

    election = db.query(models.Election).filter(models.Election.id == payload.election_id).first()
    candidate = db.query(models.Candidate).filter(models.Candidate.id == payload.candidate_id).first()
    if not election or not candidate or candidate.election_id != election.id:
        raise HTTPException(status_code=400, detail="Invalid election or candidate")

    # enforce unique vote per user per election via constraint; catch conflict
    vote = models.Vote(user_id=current_user.id, election_id=election.id, candidate_id=candidate.id)
    db.add(vote)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="User has already voted in this election")
    db.refresh(vote)
    return vote


@app.get("/results/{election_id}")
def get_results(election_id: int, db: Session = Depends(get_db)):
    from sqlalchemy import func
    rows = (
        db.query(models.Candidate.id, models.Candidate.name, func.count(models.Vote.id).label("votes"))
        .outerjoin(models.Vote, models.Vote.candidate_id == models.Candidate.id)
        .filter(models.Candidate.election_id == election_id)
        .group_by(models.Candidate.id, models.Candidate.name)
        .order_by(func.count(models.Vote.id).desc())
        .all()
    )
    return [{"candidate_id": r[0], "candidate_name": r[1], "votes": int(r[2])} for r in rows]


@app.post("/resume/generate", response_model=ResumeOut)
async def generate_resume(payload: ResumeInput):
    content = await generate_resume_markdown(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        summary=payload.summary,
        skills=payload.skills,
        experiences=payload.experiences,
        education=payload.education,
    )
    return ResumeOut(content_markdown=content)


@app.get("/")
def root():
    return {"name": settings.app_name, "env": settings.app_env}