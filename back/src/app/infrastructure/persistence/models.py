from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Profile(Base):
    __tablename__ = "people"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[bytes]
    photo: Mapped[bytes]
    created: Mapped[str]
    updated: Mapped[str]
    admin_grant: Mapped[bytes | None]
    expressions: Mapped[bytes | None]


class Template(Base):
    __tablename__ = "samples"
    id: Mapped[str] = mapped_column(primary_key=True)
    person: Mapped[str] = mapped_column(ForeignKey("people.id", ondelete="CASCADE"), index=True)
    model: Mapped[str]
    sector: Mapped[int]
    yaw: Mapped[float]
    pitch: Mapped[float]
    roll: Mapped[float]
    quality: Mapped[float]
    embedding: Mapped[bytes]
