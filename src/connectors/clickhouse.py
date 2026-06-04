import os
import json
import asyncio
from typing import List, Dict
from pydantic import BaseModel
from src.config import settings
from clickhouse_driver import async_client

class ClickHouseClient:
    """Simple async ClickHouse client wrapper.
    Uses settings defined in ``src.config.Settings``.
    """

    def __init__(self):
        self.client = async_client.AsyncClient(
            host=settings.CLICKHOUSE_HOST,
            port=settings.CLICKHOUSE_PORT,
            database=settings.CLICKHOUSE_DATABASE,
        )

    async def insert_events(self, events: List[Dict]):
        if not events:
            return
        # Prepare rows in the order of the table columns
        rows = [
            (
                e["event_time"],
                e["user_id"],
                e["method"],
                e["path"],
                e["query_params"],
                e["request_body"],
                e["response_status"],
                e.get("ip_address", ""),
                e.get("user_agent", ""),
            )
            for e in events
        ]
        query = (
            "INSERT INTO user_actions (event_time, user_id, method, path, query_params, request_body, response_status, ip_address, user_agent) "
            "VALUES"
        )
        await self.client.execute(query, rows)

# Singleton instance for the app
clickhouse_client = ClickHouseClient()
