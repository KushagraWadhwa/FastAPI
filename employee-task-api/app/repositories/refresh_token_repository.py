from sqlalchemy.orm import Session
from app.models.refresh_token import RefreshToken
from sqlalchemy import select

from datetime import datetime, timezone

class RefreshTokenRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data) -> RefreshToken:
        token = RefreshToken(**data)
        self.db.add(token)

        return token

    def get_token(self, token_hash) -> RefreshToken | None:
        statement = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        
        return self.db.scalar(statement)

    def revoke_token(self, token_hash) -> RefreshToken | None:
        token = self.get_token(token_hash)

        if not token:
            return None

        token.revoked_at = datetime.now(timezone.utc)

        return token

    def revoke_family(self, family_id) -> None:
        statement = select(RefreshToken).where(RefreshToken.family_id == family_id,  RefreshToken.revoked_at.is_(None))

        tokens = self.db.scalars(statement).all()

        revoked_at = datetime.now(timezone.utc)

        for token in tokens:
            token.revoked_at = revoked_at

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
