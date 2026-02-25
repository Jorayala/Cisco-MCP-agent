"""
Observability Service
=====================

Provides two complementary observability layers:

1. Prometheus metrics  — exported via /metrics, scraped by Prometheus, visualized in Grafana
2. Splunk HEC client   — fire-and-forget async event streaming to Splunk HTTP Event Collector

All Splunk calls are non-blocking; the app works fine without Splunk configured.
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime, timezone

import httpx
from prometheus_client import Counter, Gauge, Histogram

logger = logging.getLogger(__name__)


# ─── Prometheus Metrics ───────────────────────────────────────────────────────

# Agent-level
agent_requests_total = Counter(
    "cisco_mcp_requests_total",
    "Total agent requests",
    ["status"],          # success | error
)

agent_request_duration = Histogram(
    "cisco_mcp_request_duration_seconds",
    "Agent end-to-end latency",
    buckets=[1, 5, 10, 20, 30, 60, 120],
)

tools_used_total = Counter(
    "cisco_mcp_tools_used_total",
    "Tool calls by tool name",
    ["tool"],
)

hitl_pending_gauge = Gauge(
    "cisco_mcp_hitl_pending",
    "Current number of HITL approvals waiting",
)

hitl_decisions_total = Counter(
    "cisco_mcp_hitl_decisions_total",
    "HITL decisions by outcome",
    ["decision"],        # approved | rejected
)

# HTTP-level (populated by ObservabilityMiddleware)
http_requests_total = Counter(
    "http_requests_total",
    "HTTP requests by method, path and status code",
    ["method", "path", "status"],
)

http_request_duration = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency by method and path",
    ["method", "path"],
    buckets=[0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30],
)


# ─── Splunk HEC Client ────────────────────────────────────────────────────────

class SplunkHECClient:
    """
    Async Splunk HTTP Event Collector client.

    Reads configuration from environment variables:
        SPLUNK_HEC_URL   — full URL, e.g. https://splunk:8088/services/collector
        SPLUNK_HEC_TOKEN — HEC token
        SPLUNK_INDEX     — index name  (default: main)
        SPLUNK_SOURCE    — source name (default: cisco-mcp-agent)
        SPLUNK_ENABLED   — set 'false' to disable (default: true)

    All sends are fire-and-forget via asyncio.create_task().
    Errors are logged at WARNING level and never raised.
    """

    def __init__(self):
        self.url = os.getenv("SPLUNK_HEC_URL", "").rstrip("/")
        self.token = os.getenv("SPLUNK_HEC_TOKEN", "")
        self.index = os.getenv("SPLUNK_INDEX", "main")
        self.source = os.getenv("SPLUNK_SOURCE", "cisco-mcp-agent")
        self.enabled = (
            bool(self.url)
            and bool(self.token)
            and os.getenv("SPLUNK_ENABLED", "true").lower() != "false"
        )

        if self.enabled:
            logger.info(f"✅ Splunk HEC enabled → {self.url} (index={self.index})")
        else:
            logger.info(
                "⚠️  Splunk HEC disabled "
                "(set SPLUNK_HEC_URL + SPLUNK_HEC_TOKEN to enable)"
            )

    async def _post(self, payload: dict) -> None:
        """Internal: POST a single event payload to Splunk HEC."""
        try:
            headers = {
                "Authorization": f"Splunk {self.token}",
                "Content-Type": "application/json",
            }
            async with httpx.AsyncClient(
                timeout=5.0,
                verify=False,          # enterprise Splunk often uses self-signed certs
                follow_redirects=False, # a redirect (3xx) means wrong port or path — don't chase it
            ) as client:
                resp = await client.post(self.url, headers=headers, json=payload)
                if resp.status_code == 200:
                    pass  # success
                elif resp.status_code in (301, 302, 303, 307, 308):
                    logger.warning(
                        f"Splunk HEC redirect ({resp.status_code}) → check HEC port "
                        f"(usually 8088, not the web UI port). "
                        f"Redirect-Location: {resp.headers.get('location', 'n/a')}"
                    )
                else:
                    logger.warning(
                        f"Splunk HEC returned {resp.status_code}: {resp.text[:200]}"
                    )
        except Exception as exc:
            logger.warning(f"Splunk HEC send failed (non-critical): {exc}")

    def send_event(self, event_type: str, data: dict) -> None:
        """
        Schedule a fire-and-forget Splunk event.

        Args:
            event_type: Logical event name, e.g. 'agent_request', 'tool_call', 'hitl_decision'
            data:       Arbitrary dict merged into the event payload
        """
        if not self.enabled:
            return

        payload = {
            "time": time.time(),
            "index": self.index,
            "source": self.source,
            "sourcetype": "_json",
            "event": {
                "event_type": event_type,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                **data,
            },
        }

        # Schedule without blocking — safe to call from both sync and async contexts
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(self._post(payload))
            else:
                loop.run_until_complete(self._post(payload))
        except Exception as exc:
            logger.warning(f"Splunk task scheduling failed (non-critical): {exc}")


# Singleton
splunk = SplunkHECClient()
