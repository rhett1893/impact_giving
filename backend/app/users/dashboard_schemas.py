from pydantic import BaseModel

class DashboardResponse(BaseModel):
    email: str
    display_name: str | None
    donation_total: float
    impact_score: int
    recent_activity: list[str]
    upcoming_events: list[str]
    favorite_charities: list[str]
    