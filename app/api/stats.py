"""Query statistics tracking for observability.

Tracks per-query metrics: latency, token usage, not-found queries, etc.
Used by the /stats endpoint and admin dashboard.
"""

import time
from collections import deque
from dataclasses import dataclass
from typing import Optional

from app.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class QueryRecord:
    """Record of a single query for statistics."""

    timestamp: float
    query: str
    latency_ms: float
    tokens_used: int
    model_used: str
    was_not_found: bool = False
    session_id: str = ""
    feedback: Optional[str] = None  # 'thumbs_up' or 'thumbs_down'


class StatsTracker:
    """Tracks query statistics for observability and the admin dashboard."""

    def __init__(self, max_records: int = 10000):
        self._records: deque[QueryRecord] = deque(maxlen=max_records)
        self._feedback_log: list[dict] = []

    def record_query(
        self,
        query: str,
        latency_ms: float,
        tokens_used: int,
        model_used: str,
        was_not_found: bool = False,
        session_id: str = "",
    ) -> None:
        """Record a query for statistics."""
        record = QueryRecord(
            timestamp=time.time(),
            query=query,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            model_used=model_used,
            was_not_found=was_not_found,
            session_id=session_id,
        )
        self._records.append(record)

    def record_feedback(
        self,
        session_id: str,
        message_index: int,
        rating: str,
        query: str = "",
        comment: str = "",
    ) -> None:
        """Log user feedback on a response."""
        self._feedback_log.append(
            {
                "timestamp": time.time(),
                "session_id": session_id,
                "message_index": message_index,
                "rating": rating,
                "query": query,
                "comment": comment,
            }
        )
        logger.info(
            "feedback_recorded",
            session_id=session_id,
            rating=rating,
            query=query[:80],
        )

    def get_today_records(self) -> list[QueryRecord]:
        """Get all records from today."""
        today_start = time.time() - 86400  # Last 24 hours
        return [r for r in self._records if r.timestamp >= today_start]

    @property
    def total_queries_today(self) -> int:
        return len(self.get_today_records())

    @property
    def average_latency_ms(self) -> float:
        records = self.get_today_records()
        if not records:
            return 0.0
        return sum(r.latency_ms for r in records) / len(records)

    @property
    def p95_latency_ms(self) -> float:
        records = self.get_today_records()
        if not records:
            return 0.0
        sorted_latencies = sorted(r.latency_ms for r in records)
        idx = int(len(sorted_latencies) * 0.95)
        return sorted_latencies[min(idx, len(sorted_latencies) - 1)]

    @property
    def total_tokens_today(self) -> int:
        return sum(r.tokens_used for r in self.get_today_records())

    @property
    def estimated_cost_today_usd(self) -> float:
        """Rough cost estimate based on token usage.

        GPT-4o-mini pricing: ~$0.15/1M input + $0.60/1M output tokens
        Simplified: ~$0.30/1M tokens average
        """
        tokens = self.total_tokens_today
        return tokens * 0.0000003  # $0.30 per 1M tokens

    @property
    def not_found_queries(self) -> list[str]:
        """Top queries that returned 'not found' (reveals knowledge base gaps)."""
        records = self.get_today_records()
        not_found = [r.query for r in records if r.was_not_found]
        # Deduplicate and return top 20
        seen = set()
        unique = []
        for q in not_found:
            if q not in seen:
                seen.add(q)
                unique.append(q)
        return unique[:20]

    @property
    def feedback_summary(self) -> dict:
        """Summary of feedback received."""
        thumbs_up = sum(1 for f in self._feedback_log if f["rating"] == "thumbs_up")
        thumbs_down = sum(1 for f in self._feedback_log if f["rating"] == "thumbs_down")
        return {
            "thumbs_up": thumbs_up,
            "thumbs_down": thumbs_down,
            "total": len(self._feedback_log),
        }


# Module-level singleton
_stats_tracker: Optional[StatsTracker] = None


def get_stats_tracker() -> StatsTracker:
    """Get or create the stats tracker singleton."""
    global _stats_tracker
    if _stats_tracker is None:
        _stats_tracker = StatsTracker()
    return _stats_tracker
