from datetime import datetime, timezone
from .models import Observation

def age_seconds(observation: Observation, now: datetime) -> float:
    observed = datetime.fromisoformat(observation.observed_at.replace("Z", "+00:00"))
    current = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    return max(0.0, (current - observed).total_seconds())

def fresh_observations(observations: list[Observation], now: datetime, max_age_seconds: float) -> list[Observation]:
    return [item for item in observations if age_seconds(item, now) <= max_age_seconds]
