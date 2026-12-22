from datetime import date, datetime, timedelta
import math

from devices import Device


class MaintenanceService:
    @staticmethod
    def calculate_next(first, interval_days, reference):
        if interval_days <= 0:
            raise ValueError("Das Wartungsintervall muss größer als 0 sein.")

        if reference <= first:
            return first

        cycles = math.ceil((reference - first).days / interval_days)
        return first + timedelta(days=cycles * interval_days)


    @classmethod
    def next_for_device(cls, device, reference):
        if device.maintenance_interval <= 0:
            raise ValueError("Das Wartungsintervall muss größer als 0 sein.")

        anchor = device.next_maintenance or device.first_maintenance

        if reference <= anchor:
            candidate = anchor
        else:
            cycles = math.ceil(
                (reference - anchor).days / device.maintenance_interval
            )
            candidate = anchor + timedelta(
                days=cycles * device.maintenance_interval
            )

        if candidate <= device.end_of_life:
            return candidate

        return None

    @classmethod
    def costs_by_quarter(cls, year, reference=None):
        if year < 1:
            raise ValueError("Das Jahr muss größer als 0 sein.")

        start = date(year, 1, 1)
        end = date(year, 12, 31)

        if reference is None or reference.year != year:
            reference = start

        costs = {}

        for device in Device.find_all():
            current = cls.next_for_device(device, reference)

            while current is not None and current <= end:
                quarter = (current.month - 1) // 3 + 1
                key = (current.year, quarter)

                costs[key] = costs.get(key, 0) + device.maintenance_cost
                current += timedelta(days=device.maintenance_interval)

        return costs

    @classmethod
    def update_next_date(cls, device_id, new_date):
        device = Device.find_by_id(device_id)

        if device is None:
            raise ValueError("Das ausgewählte Gerät existiert nicht.")

        if not isinstance(new_date, date):
            raise ValueError("Der Wartungstermin muss ein Datum sein.")

        if new_date < device.first_maintenance:
            raise ValueError("Der Termin darf nicht vor der ersten Wartung liegen.")

        if new_date > device.end_of_life:
            raise ValueError("Der Termin darf nicht nach End of Life liegen.")

        device.next_maintenance = new_date
        device.last_update = datetime.now()
        device.store_data()

        return device