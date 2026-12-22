from datetime import date

from devices import Device
from reservations import Reservation
from users import User


class ReservationService:
    @staticmethod
    def overlaps(start_date, end_date, other_start, other_end):
        
        return start_date < other_end and other_start < end_date


    @classmethod
    def _validate_references_and_dates(
        cls,
        device_id,
        user_id,
        start_date,
        end_date,
    ):
        if not Device.exists(device_id):
            raise ValueError("Das ausgewählte Gerät existiert nicht.")

        if not User.exists(user_id):
            raise ValueError("Der ausgewählte Nutzer existiert nicht.")

        if not isinstance(start_date, date) or not isinstance(end_date, date):
            raise ValueError("Bitte gültige Start- und Enddaten auswählen.")

        if end_date <= start_date:
            raise ValueError("Das Ende muss nach dem Start liegen.")

    @classmethod
    def _confirmed_for_device(cls, device_id):
        reservations = Reservation.find_by_attribute("device_id", device_id)

        confirmed = [
            reservation
            for reservation in reservations
            if reservation.status == "confirmed"
        ]

        return sorted(
            confirmed,
            key=lambda reservation: (
                reservation.start_date,
                reservation.created_at,
                reservation.id,
            ),
        )

    @classmethod
    def create_reservation(
        cls,
        device_id,
        user_id,
        start_date,
        end_date,
    ):
        cls._validate_references_and_dates(
            device_id,
            user_id,
            start_date,
            end_date,
        )

        for existing in cls._confirmed_for_device(device_id):
            if cls.overlaps(
                start_date,
                end_date,
                existing.start_date,
                existing.end_date,
            ):
                raise ValueError(
                    "Dieser Zeitraum überschneidet sich "
                    "mit einer bestehenden Reservierung."
                )

        reservation = Reservation.create(
            device_id,
            user_id,
            start_date,
            end_date,
        )
        reservation.store_data()
        return reservation


    @classmethod
    def enqueue_request(
        cls,
        device_id,
        user_id,
        start_date,
        end_date,
    ):
        cls._validate_references_and_dates(
            device_id,
            user_id,
            start_date,
            end_date,
        )

        request = Reservation.create(
            device_id,
            user_id,
            start_date,
            end_date,
            status="waiting",
        )
        request.store_data()
        return request

    @classmethod
    def reservations_for_device(cls, device_id):
        return sorted(
            [
                reservation
                for reservation in Reservation.find_by_attribute(
                    "device_id", device_id
                )
                if reservation.status == "confirmed"
            ],
            key=lambda reservation: (
                reservation.start_date,
                reservation.created_at,
                reservation.id,
            ),
        )

    @classmethod
    def queue_for_device(cls, device_id):
        return sorted(
            [
                reservation
                for reservation in Reservation.find_by_attribute(
                    "device_id", device_id
                )
                if reservation.status == "waiting"
            ],
            key=lambda reservation: (
                reservation.created_at,
                reservation.id,
            ),
        )


    @classmethod
    def remove_reservation(cls, reservation_id):
        reservation = Reservation.find_by_id(reservation_id)

        if reservation is None:
            return False

        was_confirmed = reservation.status == "confirmed"
        device_id = reservation.device_id
        removed = reservation.delete()

        if removed and was_confirmed:
            cls.promote_next(device_id)

        return removed

    @classmethod
    def promote_next(cls, device_id):
        queue = cls.queue_for_device(device_id)

        if not queue:
            return None

        next_request = queue[0]

        for existing in cls._confirmed_for_device(device_id):
            if cls.overlaps(
                next_request.start_date,
                next_request.end_date,
                existing.start_date,
                existing.end_date,
            ):
                return None

        next_request.status = "confirmed"
        next_request.store_data()
        return next_request