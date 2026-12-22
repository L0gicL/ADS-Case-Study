from datetime import date, datetime
from uuid import uuid4

from database import database_connector
from serializable import Serializable


class Reservation(Serializable):
    db_connector = database_connector.get_table("reservations")

    def __init__(
        self,
        reservation_id,
        device_id,
        user_id,
        start_date,
        end_date,
        status="confirmed",
        created_at=None,
    ):
        if not reservation_id:
            raise ValueError("Die Reservierung braucht eine ID.")

        if not isinstance(device_id, int) or device_id <= 0:
            raise ValueError("Die Geräte-ID muss positiv sein.")

        if not user_id:
            raise ValueError("Die Reservierung braucht eine Nutzer-ID.")

        if not isinstance(start_date, date) or not isinstance(end_date, date):
            raise ValueError("Reservierungsdaten müssen Datumswerte sein.")

        if end_date <= start_date:
            raise ValueError("Das Ende muss nach dem Start liegen.")

        if status not in {"confirmed", "waiting"}:
            raise ValueError("Ungültiger Reservierungsstatus.")

        self.id = reservation_id
        self.device_id = device_id
        self.user_id = user_id
        self.start_date = start_date
        self.end_date = end_date
        self.status = status
        self.created_at = created_at or datetime.now()

    def to_document(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "user_id": self.user_id,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "status": self.status,
            "created_at": self.created_at,
        }

    @classmethod
    def from_document(cls, document):
        return cls(
            reservation_id=document["id"],
            device_id=document["device_id"],
            user_id=document["user_id"],
            start_date=document["start_date"],
            end_date=document["end_date"],
            status=document.get("status", "confirmed"),
            created_at=document.get("created_at"),
        )


    @classmethod
    def create(
        cls,
        device_id,
        user_id,
        start_date,
        end_date,
        status="confirmed",
    ):
        return cls(
            reservation_id=uuid4().hex,
            device_id=device_id,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            status=status,
        )