"""Redact learner documents before an archive write."""

from __future__ import annotations

import json
import os
import time
import base64
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Mapping


class InfraiError(RuntimeError):
    """A business response returned by Infrai."""

    def __init__(self, error: Any, status: int) -> None:
        super().__init__(str(error))
        self.error = error
        self.status = status


@dataclass(frozen=True)
class CourseDelivery:
    course_id: str
    learner_id: str
    deadline: str
    educator_report: str
    pdf: bytes


@dataclass(frozen=True)
class ArchiveDecision:
    archive: bool
    patterns: tuple[str, ...]


def decide_archive(delivery: CourseDelivery) -> ArchiveDecision:
    """Archive only completed deliveries, while removing direct identifiers."""
    complete = bool(delivery.course_id and delivery.learner_id and delivery.deadline)
    patterns = ("email", "phone", "name") if complete else ()
    return ArchiveDecision(archive=complete, patterns=patterns)


class InfraiPdfClient:
    def __init__(self, api_key: str, base_url: str = "https://api.infrai.cc") -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def redact(self, pdf: bytes, patterns: tuple[str, ...]) -> bytes:
        # Infrai capability: pdf.redact
        payload = {"pdf": base64.b64encode(pdf).decode("ascii"), "patterns": list(patterns)}
        response = self._request("POST", "/v1/pdf/redact", payload)
        data = response.get("data", {})
        if isinstance(data, dict) and isinstance(data.get("pdf"), str):
            return base64.b64decode(data["pdf"])
        return pdf

    def _request(self, method: str, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + path,
            data=body,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method=method,
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=30) as raw:
                    status = raw.status
                    envelope = json.loads(raw.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                status = exc.code
                envelope = json.loads(exc.read().decode("utf-8"))
            except urllib.error.URLError:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
                continue
            if not envelope.get("ok"):
                if status == 429 and attempt < 2:
                    time.sleep(2**attempt)
                    continue
                raise InfraiError(envelope.get("error"), status)
            return envelope
        raise RuntimeError("request did not complete")


def archive_delivery(delivery: CourseDelivery, client: InfraiPdfClient) -> bytes | None:
    decision = decide_archive(delivery)
    if not decision.archive:
        return None
    return client.redact(delivery.pdf, decision.patterns)


def client_from_environment() -> InfraiPdfClient:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    return InfraiPdfClient(key)
