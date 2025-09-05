from __future__ import annotations
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from app.models import Otp, User


def generate_otp_code(length: int = 6) -> str:
    return "".join(random.choices("0123456789", k=length))


def issue_otp(db: Session, user: User, purpose: str, ttl_minutes: int = 10) -> Otp:
    code = generate_otp_code()
    expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)
    otp = Otp(user_id=user.id, code=code, purpose=purpose, expires_at=expires_at)
    db.add(otp)
    db.commit()
    db.refresh(otp)
    # Demo delivery: print to console; in production, integrate email/SMS gateway
    print(f"OTP for {user.email} [{purpose}]: {code} (expires {expires_at})")
    return otp


def verify_otp(db: Session, user: User, code: str, purpose: str) -> bool:
    otp: Otp | None = (
        db.query(Otp)
        .filter(
            Otp.user_id == user.id,
            Otp.code == code,
            Otp.purpose == purpose,
            Otp.is_used == False,
            Otp.expires_at > datetime.utcnow(),
        )
        .order_by(Otp.id.desc())
        .first()
    )
    if not otp:
        return False
    otp.is_used = True
    db.add(otp)
    db.commit()
    return True