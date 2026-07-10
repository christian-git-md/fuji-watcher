"""Site-agnostic calendar schema."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel

Category = Literal["dorm", "private"]


class RoomAvailability(BaseModel):
    room: str
    category: Category
    available: int


class HutCalendar(BaseModel):
    site: str
    hut_id: str
    fetched_at: datetime
    availability: dict[date, list[RoomAvailability]]

    def category_totals(self) -> dict[date, dict[Category, int]]:
        return {
            day: {
                "dorm": sum(r.available for r in rooms if r.category == "dorm"),
                "private": sum(r.available for r in rooms if r.category == "private"),
            }
            for day, rooms in self.availability.items()
        }
