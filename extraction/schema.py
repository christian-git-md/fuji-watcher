"""Site-agnostic calendar schema."""

from datetime import date, datetime

from pydantic import BaseModel


class HutCalendar(BaseModel):
    site: str
    hut_id: str
    fetched_at: datetime
    availability: dict[date, dict[str, int]]

    def totals(self) -> dict[date, int]:
        return {day: sum(rooms.values()) for day, rooms in self.availability.items()}
