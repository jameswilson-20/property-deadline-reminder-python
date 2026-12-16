"""Small, envelope-aware client for the Infrai cron endpoint."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    """A business result returned in the Infrai response envelope."""


@dataclass
class CronClient:
    base_url: str = "https://api.infrai.cc"

    def create_cron(self, cron_expr: str, task: str) -> str:
        payload = {"cron_expr": cron_expr, "task": task}
        body = self._post("/v1/cron/create", payload)
        return str(body["job_id"])

    def _post(self, path: str, payload: dict[str, str]) -> dict:
        key = os.environ["INFRAI_API_KEY"]
        request = Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=30) as response:
                    raw = response.read().decode("utf-8")
                    status = response.status
            except HTTPError as error:
                raw = error.read().decode("utf-8")
                status = error.code
                if status == 429 and attempt < 2:
                    delay = error.headers.get("Retry-After")
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
                raise InfraiError(f"HTTP {status}: {raw}") from error
            except URLError as error:
                raise InfraiError(f"Transport error: {error.reason}") from error

            envelope = json.loads(raw)
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("message") or error))
            if status >= 400:
                raise InfraiError(f"HTTP {status}")
            return envelope.get("data") or {}
        raise InfraiError("Request did not complete")
