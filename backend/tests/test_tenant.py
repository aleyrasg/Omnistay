"""El filtro por hotel se aplica solo, sin que el módulo lo escriba en la consulta."""

import uuid

from sqlalchemy import String, create_engine, delete, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.core.db import Base, TenantMixin
from app.core.models import Hotel


class Room(TenantMixin, Base):
    __tablename__ = "test_rooms"
    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String(10))


def _db() -> tuple[Session, uuid.UUID, uuid.UUID]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine, tables=[Hotel.__table__, Room.__table__])
    a, b = uuid.uuid4(), uuid.uuid4()
    with Session(engine) as s:
        s.add_all([Hotel(id=a, name="A"), Hotel(id=b, name="B")])
        s.add_all([Room(hotel_id=a, number="101"), Room(hotel_id=b, number="201")])
        s.commit()
    return Session(engine), a, b


def test_select_filtrado_por_hotel() -> None:
    s, a, _ = _db()
    s.info["hotel_id"] = a
    assert [r.number for r in s.scalars(select(Room))] == ["101"]


def test_sin_hotel_no_filtra() -> None:
    s, _, _ = _db()
    assert len(s.scalars(select(Room)).all()) == 2


def test_delete_no_toca_otro_hotel() -> None:
    s, a, b = _db()
    s.info["hotel_id"] = a
    s.execute(delete(Room))
    s.commit()
    s.info.pop("hotel_id")
    assert [r.hotel_id for r in s.scalars(select(Room))] == [b]
