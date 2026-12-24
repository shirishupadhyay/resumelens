from datetime import date, timezone, datetime
import threading

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import DAILY_LLM_CAP

limiter = Limiter(key_func=get_remote_address)


class DailyQuotaExceededError(Exception):
    """Raised when the global daily LLM request cap has been reached."""


class DailyLLMQuota:
    """Thread-safe global daily cap to protect LLM API keys on public deployments."""

    def __init__(self, daily_cap: int):
        self.daily_cap = daily_cap
        self._lock = threading.Lock()
        self._day: date = datetime.now(timezone.utc).date()
        self._count: int = 0

    def check_and_increment(self) -> None:
        if self.daily_cap <= 0:
            return
        today = datetime.now(timezone.utc).date()
        with self._lock:
            if today != self._day:
                self._day = today
                self._count = 0
            if self._count >= self.daily_cap:
                raise DailyQuotaExceededError(
                    "Daily AI request cap reached. Please try again tomorrow."
                )
            self._count += 1

    def reset(self) -> None:
        with self._lock:
            self._day = datetime.now(timezone.utc).date()
            self._count = 0


daily_llm_quota = DailyLLMQuota(DAILY_LLM_CAP)
