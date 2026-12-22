from pathlib import Path

from tinydb import TinyDB
from tinydb.storages import JSONStorage
from tinydb_serialization import SerializationMiddleware
from tinydb_serialization.serializers import DateSerializer, DateTimeSerializer


class DatabaseConnector:
    

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.path = Path(__file__).with_name("database.json")
            cls._instance.db = None

        return cls._instance

    def _get_database(self):
        if self.db is None:
            storage = SerializationMiddleware(JSONStorage)
            storage.register_serializer(DateTimeSerializer(), "CaseStudyDateTime")
            storage.register_serializer(DateSerializer(), "CaseStudyDate")

            self.db = TinyDB(str(self.path), storage=storage)

        return self.db

    def get_table(self, table_name):
        
        if not table_name:
            raise ValueError("Der Tabellenname darf nicht leer sein.")

        return self._get_database().table(table_name)


database_connector = DatabaseConnector()