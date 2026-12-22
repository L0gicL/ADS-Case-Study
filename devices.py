from datetime import date, datetime

from tinydb import Query

from database import database_connector
from serializable import Serializable


class Device(Serializable):
    db_connector = database_connector.get_table("devices")

    def __init__(
        self,
        device_id,
        name,
        responsible_person_id,
        end_of_life,
        first_maintenance,
        next_maintenance,
        maintenance_interval,
        maintenance_cost,
        creation_date=None,
        last_update=None

    ):
        if not isinstance(device_id, int) or device_id <= 0:
            raise ValueError("Die Inventarnummer muss positiv sein.")

        if not name.strip():
            raise ValueError("Der Gerätename darf nicht leer sein.")

        if not responsible_person_id:
            raise ValueError("Bitte eine verantwortliche Person auswählen.")

        if maintenance_interval <= 0:
            raise ValueError("Das Wartungsintervall muss größer als 0 sein.")

        if maintenance_cost < 0:
            raise ValueError("Die Wartungskosten dürfen nicht negativ sein.")

        if end_of_life < first_maintenance:
            raise ValueError("End of Life darf nicht vor der ersten Wartung liegen.")

        for field_name, value in (
            ("End of Life", end_of_life),
            ("Erste Wartung", first_maintenance),
            ("Nächste Wartung", next_maintenance),
        ):
            if not isinstance(value, date):
                raise ValueError(f"{field_name} muss ein Datum sein.")
            
        if next_maintenance < first_maintenance:
            raise ValueError(
                "Die nächste Wartung darf nicht vor der ersten Wartung liegen."
            )
        self.id = device_id
        self.name = name.strip()
        self.responsible_person_id = responsible_person_id
        self.end_of_life = end_of_life
        self.first_maintenance = first_maintenance
        self.next_maintenance = next_maintenance
        self.maintenance_interval = int(maintenance_interval)
        self.maintenance_cost = float(maintenance_cost)
        self.creation_date = creation_date or datetime.now()
        self.last_update = last_update or self.creation_date

    def to_document(self):
        return {
            "id": self.id,
            "name": self.name,
            "responsible_person_id": self.responsible_person_id,
            "end_of_life": self.end_of_life,
            "first_maintenance": self.first_maintenance,
            "next_maintenance": self.next_maintenance,
            "maintenance_interval": self.maintenance_interval,
            "maintenance_cost": self.maintenance_cost,
            "creation_date": self.creation_date,
            "last_update": self.last_update,
        }

    @classmethod
    def from_document(cls, document):
        return cls(
            device_id=document["id"],
            name=document["name"],
            responsible_person_id=document["responsible_person_id"],
            end_of_life=document["end_of_life"],
            first_maintenance=document["first_maintenance"],
            next_maintenance=document["next_maintenance"],
            maintenance_interval=document["maintenance_interval"],
            maintenance_cost=document["maintenance_cost"],
            creation_date=document.get("creation_date"),
            last_update=document.get("last_update"),
        )

    @classmethod
    def exists(cls, device_id):
        return cls.db_connector.contains(Query().id == device_id)

    def update(self, **changes):
        allowed_fields = {
            "name",
            "responsible_person_id",
            "end_of_life",
            "first_maintenance",
            "next_maintenance",
            "maintenance_interval",
            "maintenance_cost",
        }

        unknown_fields = set(changes) - allowed_fields
        if unknown_fields:
            raise ValueError("Unbekannte Gerätefelder.")

        values = self.to_document()
        values.update(changes)

        updated = Device(
            device_id=values["id"],
            name=values["name"],
            responsible_person_id=values["responsible_person_id"],
            end_of_life=values["end_of_life"],
            first_maintenance=values["first_maintenance"],
            next_maintenance=values["next_maintenance"],
            maintenance_interval=values["maintenance_interval"],
            maintenance_cost=values["maintenance_cost"],
            creation_date=values["creation_date"],
            last_update=datetime.now(),
        )

        self.__dict__.update(updated.__dict__)
        self.store_data()
