"""Pure layout logic for the day timeline (no Qt, so it is unit-tested)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from models.activity import Activity


@dataclass(slots=True)
class Placement:
    """An entry clipped to the day, with its column among overlapping entries."""

    entry: Activity
    start: datetime
    end: datetime
    column: int = 0
    columns: int = 1


def build_placements(
    entries: Iterable[Activity],
    day: date,
    category_id: int | None,
    now: datetime,
) -> list[Placement]:
    """Clip entries to the day, filter by category and lay out overlaps."""
    day_start = datetime.combine(day, time.min)
    day_end = day_start + timedelta(days=1)

    placements: list[Placement] = []
    for entry in entries:
        if category_id is not None and entry.category_id != category_id:
            continue
        start = max(entry.started_at, day_start)
        end = min(entry.ended_at or now, day_end)
        if end > start:
            placements.append(Placement(entry, start, end))

    placements.sort(key=lambda placed: (placed.start, placed.end))
    assign_columns(placements)
    return placements


def assign_columns(placements: list[Placement]) -> None:
    """Spread overlapping entries over columns, like a calendar.

    ``placements`` must be sorted by start. Entries are grouped into clusters
    (chains of overlaps); inside a cluster each entry takes the first free
    column, and all entries of the cluster share its column count.
    """
    cluster: list[Placement] = []
    column_ends: list[datetime] = []
    cluster_end: datetime | None = None

    def close_cluster() -> None:
        for placed in cluster:
            placed.columns = len(column_ends)

    for item in placements:
        if cluster_end is not None and item.start >= cluster_end:
            close_cluster()
            cluster, column_ends, cluster_end = [], [], None

        for index, column_end in enumerate(column_ends):
            if item.start >= column_end:
                item.column = index
                column_ends[index] = item.end
                break
        else:
            item.column = len(column_ends)
            column_ends.append(item.end)

        cluster.append(item)
        cluster_end = item.end if cluster_end is None else max(cluster_end, item.end)

    close_cluster()
