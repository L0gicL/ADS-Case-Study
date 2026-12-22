from abc import ABC, abstractmethod

from tinydb import Query


class Serializable(ABC):
    

    db_connector = None

    @abstractmethod
    def to_document(self):
        pass
        

    @classmethod
    @abstractmethod
    def from_document(cls, document):
        pass
        

    def store_data(self):
        
        self.db_connector.upsert(
            self.to_document(),
            Query().id == self.id,
        )

    @classmethod
    def find_by_id(cls, object_id):
        
        document = cls.db_connector.get(Query().id == object_id)

        if document is None:
            return None

        return cls.from_document(document)

    @classmethod
    def find_all(cls):
        
        return [
            cls.from_document(document)
            for document in cls.db_connector.all()
        ]

    @classmethod
    def find_by_attribute(cls, attribute, value):
        
        query = Query()

        return [
            cls.from_document(document)
            for document in cls.db_connector.search(
                query[attribute] == value
            )
        ]

    def delete(self):
        
        removed = self.db_connector.remove(Query().id == self.id)
        return bool(removed)