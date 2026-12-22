from tinydb import Query

from database import database_connector
from serializable import Serializable


class User(Serializable):
    db_connector = database_connector.get_table("users")

    def __init__(self, user_id, name):
        user_id = user_id.strip().lower()
        name = name.strip()

        if not user_id or "@" not in user_id:
            raise ValueError("Bitte eine gültige E-Mail-Adresse eingeben.")

        if not name:
            raise ValueError("Der Name darf nicht leer sein.")

        self.id = user_id
        self.name = name

    def to_document(self):
        return {
            "id": self.id,
            "name": self.name,
        }

    @classmethod
    def from_document(cls, document):
        return cls(document["id"], document["name"])

    @classmethod
    def exists(cls, user_id):
        return cls.db_connector.contains(Query().id == user_id)