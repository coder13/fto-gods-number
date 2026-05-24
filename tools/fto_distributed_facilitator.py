#!/usr/bin/env python3
"""Distributed facilitator for multi-machine fto-verifier campaigns.

Runs on a small VM and coordinates batch assignment/heartbeat telemetry across
heterogeneous workers. Also serves a lightweight monitor page at `/`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import threading
import time
from dataclasses import dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

FACILITATOR_STATIC_DIR = Path(__file__).resolve().parent / "facilitator_monitor"
SHARED_MONITOR_STATIC_DIR = Path(__file__).resolve().parent / "web_monitor"


def utc_now() -> dt.datetime:
    return dt.datetime.now(tz=dt.timezone.utc)


def utc_iso(ts: dt.datetime | None) -> str | None:
    return ts.isoformat() if ts else None


@dataclass
class BatchLease:
    batch_id: int
    worker_id: str
    claimed_at: dt.datetime = field(default_factory=utc_now)
    completed_at: dt.datetime | None = None
    status: str = "claimed"


@dataclass
class WorkerState:
    worker_id: str
    hostname: str
    os: str
    gpu: str
    version: str
    current_batch: int | None = None
    batches_per_sec: float = 0.0
    status: str = "idle"
    last_seen: dt.datetime = field(default_factory=utc_now)


class CampaignState:
    def __init__(
        self,
        batch_start: int,
        batch_end: int,
        lease_timeout_sec: int = 300,
        case_file: str = "tests/cases/shallow_cases.txt",
        case_batch_count: int | None = None,
        verifier_args: list[str] | None = None,
        campaign_name: str = "",
        target_depth: int = 0,
        batch_bundle_size: int = 1,
        stop_on_solution: bool = True,
        next_scramble_depth: int = 18,
        state_path: Path | None = None,
    ) -> None:
        self.batch_start = batch_start
        self.batch_end = batch_end
        self.next_batch = batch_start
        self.lease_timeout_sec = lease_timeout_sec
        self.case_file = case_file
        self.case_batch_count = case_batch_count or (batch_end - batch_start + 1)
        self.verifier_args = verifier_args or []
        self.campaign_name = campaign_name
        self.target_depth = target_depth
        self.batch_bundle_size = max(1, batch_bundle_size)
        self.stop_on_solution = stop_on_solution
        self.next_scramble_depth = next_scramble_depth
        self.halted = False
        self.halt_reason = ""
        self.findings: list[dict[str, Any]] = []
        self.state_path = state_path
        self._lock = threading.Lock()
        self.workers: dict[str, WorkerState] = {}
        self.leases: dict[int, BatchLease] = {}
        self.completed: list[BatchLease] = []
        self._completed_ids: set[int] = set()
        self._load_state()

    @staticmethod
    def _parse_ts(value: str | None) -> dt.datetime | None:
        if not value:
            return None
        return dt.datetime.fromisoformat(value)

    def _lease_to_json(self, lease: BatchLease) -> dict[str, Any]:
        return {
            "batch_id": lease.batch_id,
            "worker_id": lease.worker_id,
            "claimed_at": utc_iso(lease.claimed_at),
            "completed_at": utc_iso(lease.completed_at),
            "status": lease.status,
        }

    def _worker_to_json(self, worker: WorkerState) -> dict[str, Any]:
        return {
            "worker_id": worker.worker_id,
            "hostname": worker.hostname,
            "os": worker.os,
            "gpu": worker.gpu,
            "version": worker.version,
            "current_batch": worker.current_batch,
            "batches_per_sec": worker.batches_per_sec,
            "status": worker.status,
            "last_seen": utc_iso(worker.last_seen),
        }

    def _load_state(self) -> None:
        if self.state_path is None or not self.state_path.exists():
            return
        try:
            payload = json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeError(f"failed to load facilitator state {self.state_path}: {exc}") from exc

        campaign = payload.get("campaign") or {}
        if int(campaign.get("batch_start", self.batch_start)) != self.batch_start:
            raise RuntimeError("facilitator state batch_start does not match configured campaign")
        if int(campaign.get("batch_end", self.batch_end)) != self.batch_end:
            raise RuntimeError("facilitator state batch_end does not match configured campaign")
        self.next_batch = max(self.batch_start, int(campaign.get("next_batch", self.next_batch)))
        self.campaign_name = str(campaign.get("campaign_name") or self.campaign_name)
        self.target_depth = int(campaign.get("target_depth", self.target_depth) or 0)
        self.batch_bundle_size = max(1, int(campaign.get("batch_bundle_size", self.batch_bundle_size) or 1))
        self.stop_on_solution = bool(campaign.get("stop_on_solution", self.stop_on_solution))
        self.next_scramble_depth = int(campaign.get("next_scramble_depth", self.next_scramble_depth) or 18)
        self.halted = bool(campaign.get("halted", False))
        self.halt_reason = str(campaign.get("halt_reason") or "")
        self.findings = list(payload.get("findings") or [])

        for item in payload.get("workers") or []:
            worker_id = str(item.get("worker_id") or "").strip()
            if not worker_id:
                continue
            self.workers[worker_id] = WorkerState(
                worker_id=worker_id,
                hostname=str(item.get("hostname") or "unknown"),
                os=str(item.get("os") or "unknown"),
                gpu=str(item.get("gpu") or "unknown"),
                version=str(item.get("version") or "unknown"),
                current_batch=item.get("current_batch"),
                batches_per_sec=float(item.get("batches_per_sec") or 0.0),
                status=str(item.get("status") or "idle"),
                last_seen=self._parse_ts(item.get("last_seen")) or utc_now(),
            )

        for item in payload.get("leases") or []:
            batch_id = int(item.get("batch_id"))
            if batch_id < self.batch_start or batch_id > self.batch_end:
                continue
            self.leases[batch_id] = BatchLease(
                batch_id=batch_id,
                worker_id=str(item.get("worker_id") or ""),
                claimed_at=self._parse_ts(item.get("claimed_at")) or utc_now(),
                completed_at=self._parse_ts(item.get("completed_at")),
                status=str(item.get("status") or "claimed"),
            )

        for item in payload.get("completed") or []:
            batch_id = int(item.get("batch_id"))
            if batch_id < self.batch_start or batch_id > self.batch_end:
                continue
            lease = BatchLease(
                batch_id=batch_id,
                worker_id=str(item.get("worker_id") or ""),
                claimed_at=self._parse_ts(item.get("claimed_at")) or utc_now(),
                completed_at=self._parse_ts(item.get("completed_at")) or utc_now(),
                status=str(item.get("status") or "completed"),
            )
            self.completed.append(lease)
            if lease.status == "completed":
                self._completed_ids.add(batch_id)
        self._advance_next_batch_locked()

    def _save_state_locked(self) -> None:
        if self.state_path is None:
            return
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "saved_at": utc_iso(utc_now()),
            "campaign": {
                "batch_start": self.batch_start,
                "batch_end": self.batch_end,
                "next_batch": self.next_batch,
                "case_file": self.case_file,
                "case_batch_count": self.case_batch_count,
                "verifier_args": self.verifier_args,
                "campaign_name": self.campaign_name,
                "target_depth": self.target_depth,
                "batch_bundle_size": self.batch_bundle_size,
                "stop_on_solution": self.stop_on_solution,
                "next_scramble_depth": self.next_scramble_depth,
                "halted": self.halted,
                "halt_reason": self.halt_reason,
            },
            "workers": [self._worker_to_json(worker) for worker in self.workers.values()],
            "leases": [self._lease_to_json(lease) for lease in self.leases.values()],
            "completed": [self._lease_to_json(lease) for lease in self.completed],
            "findings": self.findings,
        }
        tmp_path = self.state_path.with_suffix(self.state_path.suffix + ".tmp")
        tmp_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        tmp_path.replace(self.state_path)

    def _advance_next_batch_locked(self) -> None:
        while (
            self.next_batch <= self.batch_end
            and (self.next_batch in self.leases or self.next_batch in self._completed_ids)
        ):
            self.next_batch += 1

    def upsert_worker(self, payload: dict[str, Any]) -> WorkerState:
        worker_id = str(payload.get("worker_id") or "").strip()
        if not worker_id:
            raise ValueError("worker_id is required")
        with self._lock:
            existing = self.workers.get(worker_id)
            if existing is None:
                existing = WorkerState(
                    worker_id=worker_id,
                    hostname=str(payload.get("hostname") or "unknown"),
                    os=str(payload.get("os") or "unknown"),
                    gpu=str(payload.get("gpu") or "unknown"),
                    version=str(payload.get("version") or "unknown"),
                )
                self.workers[worker_id] = existing
            else:
                existing.hostname = str(payload.get("hostname") or existing.hostname)
                existing.os = str(payload.get("os") or existing.os)
                existing.gpu = str(payload.get("gpu") or existing.gpu)
                existing.version = str(payload.get("version") or existing.version)

            existing.current_batch = payload.get("current_batch")
            existing.batches_per_sec = float(payload.get("batches_per_sec") or 0.0)
            existing.status = str(payload.get("status") or existing.status)
            existing.last_seen = utc_now()
            self._save_state_locked()
            return existing

    def _expire_stale_leases(self) -> None:
        now = utc_now()
        changed = False
        for batch_id, lease in list(self.leases.items()):
            if lease.status != "claimed":
                continue
            worker = self.workers.get(lease.worker_id)
            lease_stale = (now - lease.claimed_at).total_seconds() > self.lease_timeout_sec
            worker_stale = worker is None or (now - worker.last_seen).total_seconds() > self.lease_timeout_sec
            if lease_stale or worker_stale:
                lease.status = "expired"
                lease.completed_at = now
                self.completed.append(lease)
                del self.leases[batch_id]
                self.next_batch = min(self.next_batch, batch_id)
                changed = True
        if changed:
            self._advance_next_batch_locked()
            self._save_state_locked()

    def objective(self) -> str:
        if self.campaign_name:
            return self.campaign_name
        if self.target_depth > 0:
            return f"Finding a solution at depth {self.target_depth}"
        return "Coordinating verifier batches"

    def claim_batches(self, worker_id: str) -> list[BatchLease]:
        with self._lock:
            self._expire_stale_leases()
            existing = [
                lease
                for lease in sorted(self.leases.values(), key=lambda item: item.batch_id)
                if lease.worker_id == worker_id and lease.status == "claimed"
            ]
            if existing:
                worker = self.workers.get(worker_id)
                if worker:
                    worker.current_batch = existing[0].batch_id
                    worker.status = "working"
                    worker.last_seen = utc_now()
                self._save_state_locked()
                return existing
            if self.halted:
                return []
            self._advance_next_batch_locked()
            claimed: list[BatchLease] = []
            while self.next_batch <= self.batch_end and len(claimed) < self.batch_bundle_size:
                batch_id = self.next_batch
                self.next_batch += 1
                if batch_id in self._completed_ids or batch_id in self.leases:
                    continue
                lease = BatchLease(batch_id=batch_id, worker_id=worker_id)
                self.leases[batch_id] = lease
                claimed.append(lease)
            worker = self.workers.get(worker_id)
            if worker and claimed:
                worker.current_batch = claimed[0].batch_id
                worker.status = "working"
                worker.last_seen = utc_now()
            self._save_state_locked()
            return claimed

    def complete_batch(self, payload: dict[str, Any]) -> BatchLease:
        worker_id = str(payload.get("worker_id") or "").strip()
        batch_id = int(payload.get("batch_id"))
        with self._lock:
            lease = self.leases.get(batch_id)
            if lease is None:
                for completed in self.completed:
                    if completed.batch_id == batch_id and completed.worker_id == worker_id:
                        return completed
                raise ValueError(f"batch {batch_id} not claimed")
            if lease.worker_id != worker_id:
                raise ValueError(f"batch {batch_id} owned by {lease.worker_id}, not {worker_id}")
            lease.status = "completed"
            lease.completed_at = utc_now()
            self.completed.append(lease)
            self._completed_ids.add(batch_id)
            del self.leases[batch_id]
            worker = self.workers.get(worker_id)
            if worker:
                remaining = [
                    item.batch_id
                    for item in sorted(self.leases.values(), key=lambda item: item.batch_id)
                    if item.worker_id == worker_id and item.status == "claimed"
                ]
                worker.current_batch = remaining[0] if remaining else None
                worker.status = "working" if remaining else "idle"
                worker.last_seen = utc_now()
            findings = payload.get("findings") or []
            if isinstance(findings, list) and findings:
                for finding in findings:
                    if isinstance(finding, dict):
                        record = dict(finding)
                        record["batch_id"] = batch_id
                        record["worker_id"] = worker_id
                        record["reported_at"] = utc_iso(utc_now())
                        self.findings.append(record)
                if self.stop_on_solution:
                    self.halted = True
                    self.halt_reason = "solution_found"
            self._save_state_locked()
            return lease

    def overview(self) -> dict[str, Any]:
        with self._lock:
            self._expire_stale_leases()
            now = utc_now()
            workers = []
            total_rate = 0.0
            active_workers = 0
            for worker in self.workers.values():
                age_sec = (now - worker.last_seen).total_seconds()
                active = age_sec <= self.lease_timeout_sec
                if active:
                    active_workers += 1
                    total_rate += worker.batches_per_sec
                workers.append(
                    {
                        "worker_id": worker.worker_id,
                        "hostname": worker.hostname,
                        "os": worker.os,
                        "gpu": worker.gpu,
                        "version": worker.version,
                        "status": worker.status if active else "stale",
                        "current_batch": worker.current_batch,
                        "batches_per_sec": worker.batches_per_sec,
                        "last_seen": utc_iso(worker.last_seen),
                        "seconds_since_seen": round(age_sec, 2),
                    }
                )
            workers.sort(key=lambda item: item["worker_id"])

            active_leases = [
                {
                    "batch_id": lease.batch_id,
                    "worker_id": lease.worker_id,
                    "claimed_at": utc_iso(lease.claimed_at),
                    "seconds_since_claimed": round((now - lease.claimed_at).total_seconds(), 2),
                    "case_file": self.case_file,
                    "case_batch_count": self.case_batch_count,
                    "case_batch_index": lease.batch_id % self.case_batch_count,
                    "verifier_args": self.verifier_args,
                    "target_depth": self.target_depth,
                    "batch_bundle_size": self.batch_bundle_size,
                }
                for lease in sorted(self.leases.values(), key=lambda x: x.batch_id)
            ]

            return {
                "generated_at": utc_iso(now),
                "campaign": {
                    "batch_start": self.batch_start,
                    "batch_end": self.batch_end,
                    "next_batch": self.next_batch,
                    "remaining_batches": max(0, self.batch_end - self.next_batch + 1),
                    "completed_batches": sum(1 for lease in self.completed if lease.status == "completed"),
                    "case_file": self.case_file,
                    "case_batch_count": self.case_batch_count,
                    "verifier_args": self.verifier_args,
                    "campaign_name": self.campaign_name,
                    "objective": self.objective(),
                    "target_depth": self.target_depth,
                    "batch_bundle_size": self.batch_bundle_size,
                    "stop_on_solution": self.stop_on_solution,
                    "next_scramble_depth": self.next_scramble_depth,
                    "halted": self.halted,
                    "halt_reason": self.halt_reason,
                    "next_action": (
                        f"solution found; configure a new depth-{self.next_scramble_depth} scramble"
                        if self.halted and self.halt_reason == "solution_found"
                        else ""
                    ),
                    "findings": self.findings[-10:],
                },
                "workers": {
                    "active": active_workers,
                    "registered": len(self.workers),
                    "total_batches_per_sec": round(total_rate, 4),
                    "list": workers,
                },
                "leases": {
                    "in_progress": len(active_leases),
                    "list": active_leases,
                },
            }


class Handler(BaseHTTPRequestHandler):
    state: CampaignState
    static_dir = FACILITATOR_STATIC_DIR
    shared_static_dir = SHARED_MONITOR_STATIC_DIR

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, body: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        raw = json.dumps(body, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_static(self, request_path: str) -> None:
        root = self.static_dir
        if request_path.startswith("/shared/"):
            root = self.shared_static_dir
            request_path = request_path.removeprefix("/shared")
        if request_path in {"", "/"}:
            request_path = "/index.html"

        target = (root / request_path.lstrip("/")).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        if not target.exists() or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        data = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/overview":
            self._send_json(self.state.overview())
            return
        if path.startswith("/api/"):
            self._send_json({"error": "not found"}, status=HTTPStatus.NOT_FOUND)
            return
        self._send_static(path)
        return

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/api/workers/heartbeat":
                worker = self.state.upsert_worker(payload)
                self._send_json({"ok": True, "worker_id": worker.worker_id, "last_seen": utc_iso(worker.last_seen)})
                return
            if path == "/api/batches/claim":
                worker_id = str(payload.get("worker_id") or "").strip()
                if not worker_id:
                    raise ValueError("worker_id is required")
                leases = self.state.claim_batches(worker_id)
                if not leases:
                    self._send_json({
                        "ok": True,
                        "done": True,
                        "batch_id": None,
                        "halted": self.state.halted,
                        "halt_reason": self.state.halt_reason,
                        "next_action": (
                            f"solution found; configure a new depth-{self.state.next_scramble_depth} scramble"
                            if self.state.halted and self.state.halt_reason == "solution_found"
                            else ""
                        ),
                    })
                else:
                    first = leases[0]
                    batch_ids = [lease.batch_id for lease in leases]
                    case_batch_indices = [
                        lease.batch_id % self.state.case_batch_count
                        for lease in leases
                    ]
                    self._send_json({
                        "ok": True,
                        "done": False,
                        "batch_id": first.batch_id,
                        "batch_ids": batch_ids,
                        "claimed_at": utc_iso(first.claimed_at),
                        "job": {
                            "kind": "verify_cases",
                            "case_file": self.state.case_file,
                            "case_batch_count": self.state.case_batch_count,
                            "case_batch_index": first.batch_id % self.state.case_batch_count,
                            "case_batch_indices": case_batch_indices,
                            "verifier_args": self.state.verifier_args,
                            "objective": self.state.objective(),
                            "target_depth": self.state.target_depth,
                            "batch_bundle_size": self.state.batch_bundle_size,
                            "stop_on_solution": self.state.stop_on_solution,
                            "next_scramble_depth": self.state.next_scramble_depth,
                        },
                    })
                return
            if path == "/api/batches/complete":
                lease = self.state.complete_batch(payload)
                self._send_json({"ok": True, "batch_id": lease.batch_id, "completed_at": utc_iso(lease.completed_at)})
                return
            self._send_json({"error": "not found"}, status=HTTPStatus.NOT_FOUND)
        except Exception as exc:  # broad for robust daemon responses
            self._send_json({"ok": False, "error": str(exc)}, status=HTTPStatus.BAD_REQUEST)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Distributed facilitator for fto-verifier batches")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--batch-start", type=int, default=0)
    parser.add_argument("--batch-end", type=int, required=True)
    parser.add_argument("--lease-timeout-sec", type=int, default=300)
    parser.add_argument("--case-file", default="tests/cases/shallow_cases.txt")
    parser.add_argument("--case-batch-count", type=int, default=0)
    parser.add_argument("--campaign-name", default="")
    parser.add_argument("--target-depth", type=int, default=0)
    parser.add_argument("--batch-bundle-size", type=int, default=1)
    parser.add_argument("--stop-on-solution", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--next-scramble-depth", type=int, default=18)
    parser.add_argument(
        "--state-path",
        type=Path,
        default=Path("data/facilitator_state.json"),
        help="JSON file used to persist campaign cursor, leases, workers, and completed batches.",
    )
    parser.add_argument(
        "--verifier-arg",
        action="append",
        default=[],
        help="Extra verifier argument to include in claimed jobs. Repeat for each token.",
    )
    return parser


def main() -> int:
    args = build_arg_parser().parse_args()
    state = CampaignState(
        args.batch_start,
        args.batch_end,
        lease_timeout_sec=args.lease_timeout_sec,
        case_file=args.case_file,
        case_batch_count=args.case_batch_count or None,
        verifier_args=args.verifier_arg,
        campaign_name=args.campaign_name,
        target_depth=args.target_depth,
        batch_bundle_size=args.batch_bundle_size,
        stop_on_solution=args.stop_on_solution,
        next_scramble_depth=args.next_scramble_depth,
        state_path=args.state_path,
    )
    Handler.state = state
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"facilitator listening on http://{args.host}:{args.port} batches={args.batch_start}..{args.batch_end}")
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
