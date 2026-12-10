# SPDX-FileCopyrightText: Copyright (c) 2026 engchina
# SPDX-License-Identifier: Apache-2.0

import asyncio

from auto_ontology.ingestion_service import ingest
from auto_ontology.ingestion_service.scheduler import IntervalScheduler


def test_pending_needs_a_live_loop_and_reset_counts_as_in_progress() -> None:
    scheduler = IntervalScheduler.__new__(IntervalScheduler)
    scheduler._trigger = asyncio.Event()
    scheduler._task = None
    scheduler._trigger.set()
    # A trigger nobody will consume is not a pass about to start.
    assert scheduler.pending is False

    async def locked() -> bool:
        async with ingest._reset_lock:
            return ingest.semantic_reset_in_progress()

    assert ingest.semantic_reset_in_progress() is False
    assert asyncio.run(locked()) is True
