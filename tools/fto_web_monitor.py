#!/usr/bin/env python3
"""Read-only local web monitor for long-running FTO solver jobs."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import os
import re
import subprocess
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse


ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = Path(__file__).resolve().parent / "web_monitor"
FTO_PROCESS_NAMES = (
    "fto_tool",
    "fto_find_candidates",
    "fto_center_bridge_pdb",
    "fto_verify_cases",
    "fto_handoff_manifest",
    "fto_extract_cases",
)
FTO_SCRIPT_NAMES = (
    "run_lower_bound_campaign_3050.ps1",
    "run_parallel_multiday_3050.ps1",
    "run_multiday_3050.ps1",
    "run_overnight_3050.ps1",
    "probe_top_candidates.ps1",
    "watch_candidate_logs.ps1",
    "watch_heuristic_ntfy.ps1",
)
RECENT_SECONDS = 15 * 60
TAIL_BYTES = 128 * 1024
RATE_TAIL_BYTES = 32 * 1024
DEFAULT_LOG_LIST_LIMIT = 80
DEFAULT_REPORT_LIMIT = 20
DEFAULT_CANDIDATE_RUN_SCAN_LIMIT = 80
DEFAULT_CHUNK_LIMIT = 8
MAX_TAIL_BYTES = 512 * 1024
CLIENT_DISCONNECT_ERRORS = (BrokenPipeError, ConnectionAbortedError, ConnectionResetError)
PROOF_SUMMARY_CACHE_SECONDS = 10.0
EVEN_EDGE_COUNT = 239_500_800
CENTER_BRIDGE_COUNT = 369_600 * 220
CHUNK_LOG_RE = re.compile(r"^(?P<run>.+)_chunk_(?P<chunk>\d{4})\.log$")
CHUNK_PROGRESS_LOG_RE = re.compile(r"^.+_chunk_\d{4}\.progress\.log$")
PROOF_SUMMARY_CACHE: dict[str, Any] = {}


def utc_iso(timestamp: float | None) -> str | None:
    if timestamp is None:
        return None
    return dt.datetime.fromtimestamp(timestamp, tz=dt.timezone.utc).isoformat()


def rel_path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def file_stat(path: Path, root: Path) -> dict[str, Any]:
    stat = path.stat()
    return {
        "path": rel_path(path, root),
        "bytes": stat.st_size,
        "mtime": utc_iso(stat.st_mtime),
        "mtime_epoch": stat.st_mtime,
    }


def newest_files(directory: Path, pattern: str, limit: int | None = None) -> list[Path]:
    if not directory.exists():
        return []
    paths = list(directory.glob(pattern))
    paths.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    return paths[:limit] if limit is not None and limit >= 0 else paths


def count_files(directory: Path, pattern: str) -> int:
    if not directory.exists():
        return 0
    return sum(1 for _ in directory.glob(pattern))


def query_int(query: dict[str, list[str]], key: str, fallback: int, minimum: int = 0, maximum: int | None = None) -> int:
    raw = query.get(key, [None])[0]
    if raw is None:
        return fallback
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return fallback
    value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def parse_key_values(line: str) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    for key, value in re.findall(r"(\w+)=(\"[^\"]*\"|[^\s]+)", line):
        fields[key] = parse_scalar(value)
    return fields


def parse_iso_epoch(value: Any) -> float | None:
    if not isinstance(value, str) or not value:
        return None
    text = value.strip().strip('"')
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    text = re.sub(r"(\.\d{6})\d+(?=(?:[+-]\d\d:\d\d)?$)", r"\1", text)
    try:
        return dt.datetime.fromisoformat(text).timestamp()
    except ValueError:
        return None


def artifact_path(root: Path, value: Any, fallback: Path) -> Path:
    if isinstance(value, str) and value:
        raw = Path(value.replace("\\", os.sep))
        return raw if raw.is_absolute() else root / raw
    return fallback


def parse_scalar(value: str) -> Any:
    cleaned = value.strip().strip('"')
    normalized = cleaned.lower()
    if normalized in {"yes", "true", "on"}:
        return True
    if normalized in {"no", "false", "off"}:
        return False
    if re.fullmatch(r"-?\d+", cleaned):
        try:
            return int(cleaned)
        except ValueError:
            return cleaned
    return cleaned


def parse_layer(line: str) -> dict[str, Any] | None:
    if not line.startswith("layer depth="):
        return None
    layer: dict[str, Any] = {}
    for key, value in re.findall(r"(\w+)=([^\s]+)", line):
        layer[key] = parse_scalar(value)
    return layer


def parse_metadata(path: Path) -> dict[str, Any]:
    metadata: dict[str, Any] = {}
    layers: list[dict[str, Any]] = []
    try:
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line:
                    continue
                layer = parse_layer(line)
                if layer is not None:
                    layers.append(layer)
                    continue
                if "=" in line:
                    key, value = line.split("=", 1)
                    metadata[key.strip()] = parse_scalar(value)
    except OSError as exc:
        metadata["error"] = str(exc)
    if layers:
        metadata["layers"] = layers
        metadata["latest_layer"] = layers[-1]
    return metadata


def enrich_edge_progress(item: dict[str, Any]) -> dict[str, Any]:
    metadata = item.get("metadata", {})
    visited = metadata.get("visited")
    depth = metadata.get("max_depth_completed", metadata.get("completed_depth"))
    frontier = metadata.get("frontier_size")
    if isinstance(visited, int):
        metadata["edge_total"] = EVEN_EDGE_COUNT
        metadata["edge_remaining"] = max(0, EVEN_EDGE_COUNT - visited)
        metadata["edge_coverage_percent"] = round((visited / EVEN_EDGE_COUNT) * 100.0, 4)
    if isinstance(depth, int):
        metadata["edge_lower_bound"] = depth
        metadata["edge_no_solution_through"] = max(0, depth - 1)
    if isinstance(visited, int) and visited >= EVEN_EDGE_COUNT:
        metadata["edge_complete"] = True
    elif isinstance(frontier, int) and frontier == 0:
        metadata["edge_complete"] = True
    else:
        metadata["edge_complete"] = False
    return item


def is_center_bridge_metadata(metadata: dict[str, Any]) -> bool:
    return (
        metadata.get("artifact_kind") == "center_bridge_pdb"
        or "fto_center_bridge_pdb_metadata_version" in metadata
        or {"full_orbit", "mask_orbit", "mask_color"}.issubset(metadata.keys())
    )


def enrich_pdb_progress(item: dict[str, Any]) -> dict[str, Any]:
    metadata = item.get("metadata", {})
    if is_center_bridge_metadata(metadata):
        item["pdb_kind"] = "center_bridge"
        visited = metadata.get("visited")
        depth = metadata.get("max_depth_completed")
        if isinstance(visited, int):
            metadata["bridge_total"] = CENTER_BRIDGE_COUNT
            metadata["bridge_remaining"] = max(0, CENTER_BRIDGE_COUNT - visited)
            metadata["bridge_coverage_percent"] = round((visited / CENTER_BRIDGE_COUNT) * 100.0, 4)
            metadata["bridge_complete"] = visited >= CENTER_BRIDGE_COUNT
        if isinstance(depth, int):
            metadata["bridge_lower_bound"] = depth
            metadata["bridge_no_solution_through"] = max(0, depth - 1)
        return item

    item["pdb_kind"] = "edge"
    return enrich_edge_progress(item)


def newest_mtime(paths: list[Path]) -> float | None:
    mtimes = []
    for path in paths:
        try:
            mtimes.append(path.stat().st_mtime)
        except OSError:
            pass
    return max(mtimes) if mtimes else None


def discover_checkpoints(root: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for meta_path in sorted((root / "data" / "checkpoints").glob("*/*checkpoint.meta.txt")):
        metadata = parse_metadata(meta_path)
        checkpoint_dir = meta_path.parent
        table_path = checkpoint_dir / str(metadata.get("table_path", "edge_table.pdb"))
        frontier_path = checkpoint_dir / str(metadata.get("frontier_path", "frontier.bin"))
        item = {
            **file_stat(meta_path, root),
            "name": checkpoint_dir.name,
            "checkpoint_dir": rel_path(checkpoint_dir, root),
            "metadata": metadata,
            "table_present": table_path.exists(),
            "frontier_present": frontier_path.exists(),
        }
        out.append(enrich_edge_progress(item))
    out.sort(key=lambda item: item.get("mtime_epoch", 0), reverse=True)
    return out


def parse_verifier_checkpoint(path: Path, root: Path) -> dict[str, Any] | None:
    try:
        stat = file_stat(path, root)
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                checkpoint = obj.get("verifier_checkpoint") if isinstance(obj, dict) else None
                if not isinstance(checkpoint, dict):
                    continue
                completed = checkpoint.get("completed_no_solution_through")
                active_depth = checkpoint.get("active_depth")
                completed_survivors = checkpoint.get("completed_survivors")
                survivor_count = checkpoint.get("active_survivor_count")
                active_nodes = checkpoint.get("active_depth_nodes")
                max_active_survivors = checkpoint.get("max_active_survivors")
                benchmark_partial = checkpoint.get("benchmark_partial")
                remaining_survivors = None
                survivor_percent = None
                if isinstance(completed_survivors, int) and isinstance(survivor_count, int) and survivor_count > 0:
                    completed_survivors = min(completed_survivors, survivor_count)
                    remaining_survivors = max(0, survivor_count - completed_survivors)
                    survivor_percent = round((completed_survivors / survivor_count) * 100.0, 4)
                return {
                    **stat,
                    "name": checkpoint.get("name"),
                    "max_depth": checkpoint.get("max_depth"),
                    "completed_no_solution_through": completed,
                    "certified_lower_bound": completed + 1 if isinstance(completed, int) else None,
                    "active_depth": active_depth,
                    "active_prefix_depth": checkpoint.get("active_prefix_depth"),
                    "completed_survivors": completed_survivors,
                    "active_survivor_count": survivor_count,
                    "remaining_survivors": remaining_survivors,
                    "survivor_progress_percent": survivor_percent,
                    "active_depth_nodes": active_nodes,
                    "max_active_survivors": max_active_survivors,
                    "benchmark_partial": benchmark_partial,
                    "nodes_by_depth": checkpoint.get("nodes_by_depth"),
                    "scramble": checkpoint.get("scramble"),
                }
    except OSError:
        return None
    return None


def discover_verifier_checkpoints(root: Path, limit: int | None = None) -> list[dict[str, Any]]:
    proof_dir = root / "data" / "proofs"
    checkpoints: list[dict[str, Any]] = []
    for path in newest_files(proof_dir, "*.checkpoint.jsonl", limit):
        checkpoint = parse_verifier_checkpoint(path, root)
        if checkpoint:
            checkpoints.append(checkpoint)
    checkpoints.sort(key=lambda item: item.get("mtime_epoch", 0), reverse=True)
    return checkpoints


def parse_verifier_metrics(path: Path, root: Path) -> dict[str, Any] | None:
    latest: dict[str, Any] | None = None
    try:
        stat = file_stat(path, root)
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                metrics = obj.get("verifier_metrics") if isinstance(obj, dict) else None
                if isinstance(metrics, dict):
                    latest = metrics
        if latest is None:
            return None
        return {
            **stat,
            **latest,
        }
    except OSError:
        return None


def discover_verifier_metrics(root: Path, limit: int | None = None) -> list[dict[str, Any]]:
    proof_dir = root / "data" / "proofs"
    metrics_items: list[dict[str, Any]] = []
    for path in newest_files(proof_dir, "*.metrics.jsonl", limit):
        metrics = parse_verifier_metrics(path, root)
        if metrics:
            metrics_items.append(metrics)
    metrics_items.sort(key=lambda item: item.get("mtime_epoch", 0), reverse=True)
    return metrics_items


def is_proof_report_path(path: Path) -> bool:
    name = path.name
    return (
        name.endswith(".jsonl")
        and not name.endswith(".checkpoint.jsonl")
        and not name.endswith(".metrics.jsonl")
    )


def discover_pdbs(root: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    meta_paths = list((root / "data").glob("*.pdb.meta.txt"))
    meta_paths += list((root / "data" / "bridges").glob("*.pdb.meta.txt"))
    for meta_path in sorted(meta_paths):
        metadata = parse_metadata(meta_path)
        raw_table_path = Path(str(metadata.get("table_path", "")).replace("\\", os.sep))
        table_path = raw_table_path if raw_table_path.is_absolute() else root / raw_table_path
        if not table_path.exists():
            table_path = meta_path.with_suffix("").with_suffix("")
        item = {
            **file_stat(meta_path, root),
            "name": meta_path.name.removesuffix(".pdb.meta.txt"),
            "metadata": metadata,
            "table_present": table_path.exists(),
            "table_path": rel_path(table_path, root) if table_path.exists() else metadata.get("table_path"),
        }
        out.append(enrich_pdb_progress(item))
    out.sort(
        key=lambda item: (
            int(item["metadata"].get("max_depth_completed", -1)),
            item.get("mtime_epoch", 0),
        ),
        reverse=True,
    )
    return out


def parse_jsonl_report(path: Path, root: Path, kind: str) -> dict[str, Any]:
    header: dict[str, Any] = {}
    summary: dict[str, Any] = {}
    rows = 0
    best: list[dict[str, Any]] = []
    best_proof: dict[str, Any] | None = None
    max_proved_no_solution_through: int | None = None
    total_nodes = 0
    total_time_ms = 0
    total_gpu_prefix_score_ms = 0
    total_gpu_ida_ms = 0
    total_gpu_ida_nodes = 0
    total_gpu_ida_batches = 0
    total_gpu_ida_queue_wait_ms = 0
    total_gpu_child_evaluated = 0
    total_gpu_child_pruned = 0
    found_count = 0
    errors: list[str] = []
    try:
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for line_number, raw_line in enumerate(handle, 1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(f"line {line_number}: {exc.msg}")
                    continue
                if not isinstance(obj, dict):
                    errors.append(f"line {line_number}: expected JSON object")
                    continue
                if "candidate_report" in obj:
                    header = obj["candidate_report"]
                elif "proof_report" in obj:
                    header = obj["proof_report"]
                elif "summary" in obj:
                    summary = obj["summary"]
                else:
                    rows += 1
                    if isinstance(obj, dict):
                        nodes = obj.get("nodes")
                        time_ms = obj.get("time_ms")
                        gpu_prefix_score_ms = obj.get("gpu_prefix_score_ms")
                        gpu_ida_ms = obj.get("gpu_ida_ms")
                        gpu_ida_nodes = obj.get("gpu_ida_nodes")
                        gpu_ida_batches = obj.get("gpu_ida_batches")
                        gpu_ida_queue_wait_ms = obj.get("gpu_ida_queue_wait_ms")
                        gpu_child_evaluated = obj.get("gpu_child_evaluated")
                        gpu_child_pruned = obj.get("gpu_child_pruned")
                        if isinstance(nodes, int):
                            total_nodes += nodes
                        if isinstance(time_ms, int):
                            total_time_ms += time_ms
                        if isinstance(gpu_prefix_score_ms, int):
                            total_gpu_prefix_score_ms += gpu_prefix_score_ms
                        if isinstance(gpu_ida_ms, int):
                            total_gpu_ida_ms += gpu_ida_ms
                        if isinstance(gpu_ida_nodes, int):
                            total_gpu_ida_nodes += gpu_ida_nodes
                        if isinstance(gpu_ida_batches, int):
                            total_gpu_ida_batches += gpu_ida_batches
                        if isinstance(gpu_ida_queue_wait_ms, int):
                            total_gpu_ida_queue_wait_ms += gpu_ida_queue_wait_ms
                        if isinstance(gpu_child_evaluated, int):
                            total_gpu_child_evaluated += gpu_child_evaluated
                        if isinstance(gpu_child_pruned, int):
                            total_gpu_child_pruned += gpu_child_pruned
                        if obj.get("found") is True:
                            found_count += 1
                    if kind == "proof" and isinstance(obj, dict):
                        proved = obj.get("proved_no_solution_through")
                        if isinstance(proved, int) and (
                            max_proved_no_solution_through is None
                            or proved > max_proved_no_solution_through
                        ):
                            max_proved_no_solution_through = proved
                            best_proof = obj
                    if len(best) < 5:
                        best.append(obj)
    except OSError as exc:
        errors.append(str(exc))
    return {
        **file_stat(path, root),
        "kind": kind,
        "header": header,
        "summary": summary,
        "rows": rows,
        "total_nodes": total_nodes,
        "total_time_ms": total_time_ms,
        "nodes_per_second": (
            total_nodes / (total_time_ms / 1000.0)
            if total_time_ms > 0
            else None
        ),
        "gpu_prefix_score_ms": total_gpu_prefix_score_ms,
        "gpu_ida_ms": total_gpu_ida_ms,
        "gpu_ida_nodes": total_gpu_ida_nodes,
        "gpu_ida_nodes_per_second": (
            total_gpu_ida_nodes / (total_gpu_ida_ms / 1000.0)
            if total_gpu_ida_ms > 0
            else None
        ),
        "gpu_ida_batches": total_gpu_ida_batches,
        "gpu_ida_queue_wait_ms": total_gpu_ida_queue_wait_ms,
        "gpu_child_evaluated": total_gpu_child_evaluated,
        "gpu_child_pruned": total_gpu_child_pruned,
        "gpu_child_prune_percent": (
            (100.0 * total_gpu_child_pruned / total_gpu_child_evaluated)
            if total_gpu_child_evaluated > 0
            else None
        ),
        "gpu_heuristic_stack": (
            summary.get("gpu_heuristic_stack")
            or header.get("gpu_heuristic_stack")
        ),
        "gpu_full_projection_enabled": (
            summary.get("gpu_full_projection_enabled")
            if "gpu_full_projection_enabled" in summary
            else header.get("gpu_full_projection_enabled")
        ),
        "gpu_child_pruning_enabled": (
            summary.get("gpu_child_pruning_enabled")
            if "gpu_child_pruning_enabled" in summary
            else header.get("gpu_child_pruning_enabled")
        ),
        "gpu_ida_node_percent": (
            (100.0 * total_gpu_ida_nodes / total_nodes)
            if total_nodes > 0
            else None
        ),
        "found_count": found_count,
        "sample_rows": best,
        "max_proved_no_solution_through": max_proved_no_solution_through,
        "certified_lower_bound": (
            max_proved_no_solution_through + 1
            if max_proved_no_solution_through is not None
            else None
        ),
        "best_proof": best_proof,
        "errors": errors,
    }


def candidate_sort_key(row: dict[str, Any]) -> tuple[int, ...]:
    def as_int(value: Any) -> int:
        return value if isinstance(value, int) else -1
    def neg_escape(value: Any) -> int:
        return -value if isinstance(value, int) else -999

    return (
        as_int(row.get("initial_h")),
        as_int(row.get("center_bridge_h", row.get("bridge_h"))),
        as_int(row.get("center_bridge_pressure")),
        as_int(row.get("orbit_conflict_score")),
        as_int(row.get("orbit_best_child_h")),
        neg_escape(row.get("orbit_escape_moves")),
        as_int(row.get("edge_h")),
        as_int(row.get("center_h")),
        as_int(row.get("center_pair_h")),
        -as_int(row.get("sample")),
    )


def candidate_run_name(path: Path) -> str:
    match = re.match(r"(.+)_chunk_\d{4}$", path.stem)
    return match.group(1) if match else path.stem


def scan_candidate_report(path: Path, root: Path) -> dict[str, Any]:
    stat = file_stat(path, root)
    summary: dict[str, Any] = {}
    header: dict[str, Any] = {}
    best: dict[str, Any] | None = None
    rows = 0
    errors: list[str] = []
    try:
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for line_number, raw_line in enumerate(handle, 1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(f"line {line_number}: {exc.msg}")
                    continue
                if not isinstance(obj, dict):
                    errors.append(f"line {line_number}: expected JSON object")
                    continue
                if "candidate_report" in obj:
                    header = obj["candidate_report"]
                elif "summary" in obj:
                    summary = obj["summary"]
                elif isinstance(obj, dict) and "rank" in obj:
                    rows += 1
                    if best is None or candidate_sort_key(obj) > candidate_sort_key(best):
                        best = obj
    except OSError as exc:
        errors.append(str(exc))
    return {
        **stat,
        "run_name": candidate_run_name(path),
        "header": header,
        "summary": summary,
        "rows": rows,
        "best": best,
        "errors": errors,
    }


def discover_candidate_runs(root: Path, max_reports: int | None = None) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    candidate_dir = root / "data" / "candidates"
    if not candidate_dir.exists():
        return []

    for path in newest_files(candidate_dir, "*.jsonl", max_reports):
        report = scan_candidate_report(path, root)
        run_name = str(report["run_name"])
        group = groups.setdefault(
            run_name,
            {
                "run_name": run_name,
                "reports": 0,
                "rows": 0,
                "samples": 0,
                "kept": 0,
                "latest_mtime_epoch": 0.0,
                "latest_update": None,
                "best": None,
                "best_path": None,
                "errors": 0,
            },
        )
        group["reports"] += 1
        group["rows"] += int(report.get("rows", 0))
        summary = report.get("summary", {})
        header = report.get("header", {})
        if isinstance(summary, dict):
            samples = summary.get("samples", header.get("samples") if isinstance(header, dict) else 0)
            kept = summary.get("kept", header.get("keep") if isinstance(header, dict) else 0)
            if isinstance(samples, int):
                group["samples"] += samples
            if isinstance(kept, int):
                group["kept"] += kept
        if report.get("errors"):
            group["errors"] += len(report["errors"])
        mtime_epoch = float(report.get("mtime_epoch", 0.0))
        if mtime_epoch > float(group["latest_mtime_epoch"]):
            group["latest_mtime_epoch"] = mtime_epoch
            group["latest_update"] = report.get("mtime")
        best = report.get("best")
        if isinstance(best, dict):
            current_best = group.get("best")
            if current_best is None or candidate_sort_key(best) > candidate_sort_key(current_best):
                group["best"] = best
                group["best_path"] = report.get("path")

    out = list(groups.values())
    out.sort(
        key=lambda item: (
            candidate_sort_key(item["best"]) if isinstance(item.get("best"), dict) else (-1,),
            float(item.get("latest_mtime_epoch", 0.0)),
        ),
        reverse=True,
    )
    return out


def discover_proof_summary(root: Path) -> dict[str, Any]:
    proof_best: dict[str, Any] | None = None
    proof_best_report: Path | None = None
    latest_report: dict[str, Any] | None = None
    proof_dir = root / "data" / "proofs"
    verifier_checkpoints = discover_verifier_checkpoints(root, 20)
    verifier_metrics = discover_verifier_metrics(root, 20)
    active_checkpoint = verifier_checkpoints[0] if verifier_checkpoints else None
    active_metrics = verifier_metrics[0] if verifier_metrics else None
    for path in [p for p in newest_files(proof_dir, "*.jsonl", None) if is_proof_report_path(p)]:
        report_nodes = 0
        report_time_ms = 0
        report_gpu_prefix_score_ms = 0
        report_gpu_ida_ms = 0
        report_gpu_ida_nodes = 0
        report_gpu_ida_batches = 0
        report_gpu_ida_leaves = 0
        report_gpu_ida_queue_wait_ms = 0
        report_rows = 0
        report_found = 0
        report_max_proved: int | None = None
        report_summary: dict[str, Any] = {}
        try:
            stat = path.stat()
            with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
                for raw_line in handle:
                    line = raw_line.strip()
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(obj, dict):
                        continue
                    if isinstance(obj.get("summary"), dict):
                        report_summary = obj["summary"]
                        continue
                    if "proof_report" in obj:
                        continue
                    report_rows += 1
                    nodes = obj.get("nodes")
                    time_ms = obj.get("time_ms")
                    gpu_prefix_score_ms = obj.get("gpu_prefix_score_ms")
                    gpu_ida_ms = obj.get("gpu_ida_ms")
                    gpu_ida_nodes = obj.get("gpu_ida_nodes")
                    gpu_ida_batches = obj.get("gpu_ida_batches")
                    gpu_ida_leaves = obj.get("gpu_ida_leaves")
                    gpu_ida_queue_wait_ms = obj.get("gpu_ida_queue_wait_ms")
                    if isinstance(nodes, int):
                        report_nodes += nodes
                    if isinstance(time_ms, int):
                        report_time_ms += time_ms
                    if isinstance(gpu_prefix_score_ms, int):
                        report_gpu_prefix_score_ms += gpu_prefix_score_ms
                    if isinstance(gpu_ida_ms, int):
                        report_gpu_ida_ms += gpu_ida_ms
                    if isinstance(gpu_ida_nodes, int):
                        report_gpu_ida_nodes += gpu_ida_nodes
                    if isinstance(gpu_ida_batches, int):
                        report_gpu_ida_batches += gpu_ida_batches
                    if isinstance(gpu_ida_leaves, int):
                        report_gpu_ida_leaves += gpu_ida_leaves
                    if isinstance(gpu_ida_queue_wait_ms, int):
                        report_gpu_ida_queue_wait_ms += gpu_ida_queue_wait_ms
                    if obj.get("found") is True:
                        report_found += 1
                    proved = obj.get("proved_no_solution_through")
                    if not isinstance(proved, int):
                        continue
                    if report_max_proved is None or proved > report_max_proved:
                        report_max_proved = proved
                    if proof_best is None or proved > int(proof_best["proved_no_solution_through"]):
                        proof_best = {
                            "proved_no_solution_through": proved,
                            "certified_lower_bound": proved + 1,
                            "case": obj.get("name"),
                            "initial_h": obj.get("initial_h"),
                            "nodes": nodes,
                            "time_ms": time_ms,
                            "report_path": rel_path(path, root),
                            "mtime": utc_iso(stat.st_mtime),
                        }
                        proof_best_report = path
            if latest_report is None:
                latest_report = {
                    "path": rel_path(path, root),
                    "mtime": utc_iso(stat.st_mtime),
                    "mtime_epoch": stat.st_mtime,
                    "rows": report_rows,
                    "nodes": report_nodes,
                    "time_ms": report_time_ms,
                    "nodes_per_second": (
                        report_nodes / (report_time_ms / 1000.0)
                        if report_time_ms > 0
                        else None
                    ),
                    "gpu_prefix_score_ms": report_gpu_prefix_score_ms,
                    "gpu_ida_ms": report_gpu_ida_ms,
                    "gpu_ida_nodes": report_gpu_ida_nodes,
                    "gpu_ida_nodes_per_second": (
                        report_gpu_ida_nodes / (report_gpu_ida_ms / 1000.0)
                        if report_gpu_ida_ms > 0
                        else None
                    ),
                    "gpu_ida_batches": report_gpu_ida_batches,
                    "gpu_ida_leaves": report_gpu_ida_leaves,
                    "gpu_ida_queue_wait_ms": report_gpu_ida_queue_wait_ms,
                    "gpu_ida_node_percent": (
                        (100.0 * report_gpu_ida_nodes / report_nodes)
                        if report_nodes > 0
                        else None
                    ),
                    "found": report_found,
                    "max_proved_no_solution_through": report_max_proved,
                    "certified_lower_bound": (
                        report_max_proved + 1
                        if isinstance(report_max_proved, int)
                        else None
                    ),
                    "passed": report_summary.get("passed"),
                    "failed": report_summary.get("failed"),
                }
        except OSError:
            continue
    latest_campaign = discover_latest_campaign(root, 20)
    thresholds: list[int] = []
    threshold_text = latest_campaign.get("ntfy_proof_thresholds") if latest_campaign else None
    if isinstance(threshold_text, str):
        for part in threshold_text.split(","):
            part = part.strip()
            if part.isdigit():
                thresholds.append(int(part))
    proved_best = proof_best.get("proved_no_solution_through") if proof_best else None
    next_threshold = next(
        (threshold for threshold in sorted(set(thresholds)) if not isinstance(proved_best, int) or threshold > proved_best),
        None,
    )
    return {
        "max_proved_no_solution_through": (
            proof_best.get("proved_no_solution_through") if proof_best else None
        ),
        "certified_lower_bound": (
            proof_best.get("certified_lower_bound") if proof_best else None
        ),
        "best": proof_best,
        "report": rel_path(proof_best_report, root) if proof_best_report else None,
        "latest_report": latest_report,
        "active_checkpoint": active_checkpoint,
        "active_metrics": active_metrics,
        "verifier_checkpoints": verifier_checkpoints,
        "verifier_metrics": verifier_metrics,
        "ntfy_thresholds": sorted(set(thresholds)),
        "next_threshold": next_threshold,
        "next_certified_lower_bound": next_threshold + 1 if isinstance(next_threshold, int) else None,
    }


def cached_proof_summary(root: Path) -> dict[str, Any]:
    cache_key = str(root.resolve())
    now = time.time()
    cached = PROOF_SUMMARY_CACHE.get(cache_key)
    if (
        isinstance(cached, dict)
        and now - float(cached.get("created_at", 0.0)) <= PROOF_SUMMARY_CACHE_SECONDS
    ):
        summary = cached.get("summary")
        if isinstance(summary, dict):
            return summary
    summary = discover_proof_summary(root)
    PROOF_SUMMARY_CACHE[cache_key] = {
        "created_at": now,
        "summary": summary,
    }
    return summary


def discover_reports(root: Path, limit: int | None = DEFAULT_REPORT_LIMIT) -> dict[str, Any]:
    candidate_paths = newest_files(root / "data" / "candidates", "*.jsonl", limit)
    candidates = [
        parse_jsonl_report(path, root, "candidate")
        for path in candidate_paths
    ]
    candidates.sort(key=lambda item: item.get("mtime_epoch", 0), reverse=True)
    return {
        "candidates": candidates,
        "candidate_runs": discover_candidate_runs(root, DEFAULT_CANDIDATE_RUN_SCAN_LIMIT),
        "total_candidate_reports": count_files(root / "data" / "candidates", "*.jsonl"),
        "total_proof_reports": len([p for p in (root / "data" / "proofs").glob("*.jsonl") if is_proof_report_path(p)]),
        "report_limit": limit,
    }


def discover_proof_reports(root: Path, limit: int = DEFAULT_REPORT_LIMIT, offset: int = 0) -> dict[str, Any]:
    proof_dir = root / "data" / "proofs"
    proof_paths = [p for p in newest_files(proof_dir, "*.jsonl", None) if is_proof_report_path(p)]
    total = len(proof_paths)
    page_paths = proof_paths[offset:offset + limit]
    proofs = [
        parse_jsonl_report(path, root, "proof")
        for path in page_paths
    ]
    proofs.sort(key=lambda item: item.get("mtime_epoch", 0), reverse=True)
    return {
        "proofs": proofs,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def tail_text(path: Path, max_bytes: int = TAIL_BYTES) -> str:
    size = path.stat().st_size
    with path.open("rb") as handle:
        if size > max_bytes:
            handle.seek(-max_bytes, os.SEEK_END)
            handle.readline()
        data = handle.read()
    return data.decode("utf-8", errors="replace")


def head_text(path: Path, max_bytes: int = 32 * 1024) -> str:
    with path.open("rb") as handle:
        data = handle.read(max_bytes)
    return data.decode("utf-8", errors="replace")


def parse_candidate_telemetry_line(line: str) -> dict[str, Any] | None:
    if "candidate_progress" not in line and "candidate_gpu" not in line:
        return None
    fields: dict[str, Any] = {}
    for key, value in re.findall(r"(\w+)=(\"[^\"]*\"|[^\s]+)", line):
        fields[key] = parse_scalar(value)
    if "candidate_gpu" in line:
        fields["telemetry"] = "candidate_gpu"
    else:
        fields["telemetry"] = "candidate_progress"
    return fields if fields else None


def candidate_progress_from_log(path: Path, root: Path) -> dict[str, Any] | None:
    try:
        text = tail_text(path, RATE_TAIL_BYTES)
        stat = path.stat()
    except OSError:
        return None

    rows = [
        parsed
        for line in text.splitlines()
        if (parsed := parse_candidate_telemetry_line(line)) is not None
    ]
    if not rows:
        return None
    latest = rows[-1]
    latest_progress = next(
        (row for row in reversed(rows) if row.get("telemetry") == "candidate_progress"),
        None,
    )

    elapsed_ms = latest.get("elapsed_ms")
    evaluated = latest.get("evaluated")
    if isinstance(elapsed_ms, int) and elapsed_ms > 0 and isinstance(evaluated, int):
        latest["evaluations_per_second_overall"] = evaluated / (elapsed_ms / 1000.0)

    for previous in reversed(rows[:-1]):
        previous_elapsed = previous.get("elapsed_ms")
        previous_evaluated = previous.get("evaluated")
        if not isinstance(previous_elapsed, int) or not isinstance(previous_evaluated, int):
            continue
        if not isinstance(elapsed_ms, int) or not isinstance(evaluated, int):
            continue
        delta_ms = elapsed_ms - previous_elapsed
        delta_evaluated = evaluated - previous_evaluated
        if delta_ms > 0 and delta_evaluated >= 0:
            latest["evaluations_per_second_recent"] = delta_evaluated / (delta_ms / 1000.0)
            latest["rate_window_evaluations"] = delta_evaluated
            latest["rate_window_ms"] = delta_ms
            break

    if latest_progress is not None:
        for key in (
            "unique_states",
            "kept",
            "best_h",
            "best_edge_h",
            "best_vertex_h",
            "best_center_h",
            "best_center0_h",
            "best_center1_h",
            "best_center_pair_h",
            "best_center_bridge_h",
            "best_bridge_h",
            "best_orbit_conflict_score",
            "best_orbit_best_child_h",
            "best_orbit_escape_moves",
            "best_orbit_conflict_moves",
            "best_macro_applied",
            "best_sample",
        ):
            if key not in latest and key in latest_progress:
                latest[key] = latest_progress[key]
    if "best_bridge_h" not in latest and "best_center_bridge_h" in latest:
        latest["best_bridge_h"] = latest["best_center_bridge_h"]
    if latest.get("telemetry") == "candidate_gpu":
        latest["gpu_event"] = latest.get("event")
        latest["gpu_batch"] = latest.get("batch")
    latest["path"] = rel_path(path, root)
    latest["mtime"] = utc_iso(stat.st_mtime)
    latest["mtime_epoch"] = stat.st_mtime
    return latest


def discover_candidate_progress(root: Path, max_logs: int = 40) -> dict[str, Any] | None:
    log_dir = root / "data" / "logs"
    if not log_dir.exists():
        return None
    now = time.time()
    logs = []
    for path in newest_files(log_dir, "*.log", max_logs):
        progress = candidate_progress_from_log(path, root)
        if progress is None:
            continue
        logs.append(progress)

    active = [
        item for item in logs
        if isinstance(item.get("mtime_epoch"), float)
        and now - item["mtime_epoch"] <= RECENT_SECONDS
        and isinstance(item.get("evaluations_per_second_recent"), float)
    ]
    if not active:
        return None

    total_recent = sum(float(item.get("evaluations_per_second_recent", 0.0)) for item in active)
    total_overall = sum(float(item.get("evaluations_per_second_overall", 0.0)) for item in active)
    total_evaluated = sum(int(item.get("evaluated", 0)) for item in active if isinstance(item.get("evaluated"), int))
    total_unique = sum(int(item.get("unique_states", 0)) for item in active if isinstance(item.get("unique_states"), int))
    def best_int(key: str) -> int | None:
        values = [item.get(key) for item in active if isinstance(item.get(key), int)]
        return max(values) if values else None

    latest_gpu = next(
        (item for item in active if item.get("telemetry") == "candidate_gpu"),
        None,
    )
    return {
        "active_logs": len(active),
        "evaluations_per_second_recent": total_recent,
        "evaluations_per_second_overall": total_overall,
        "evaluated": total_evaluated,
        "unique_states": total_unique,
        "best_h": best_int("best_h"),
        "best_edge_h": best_int("best_edge_h"),
        "best_vertex_h": best_int("best_vertex_h"),
        "best_center_h": best_int("best_center_h"),
        "best_center0_h": best_int("best_center0_h"),
        "best_center1_h": best_int("best_center1_h"),
        "best_center_pair_h": best_int("best_center_pair_h"),
        "best_bridge_h": best_int("best_bridge_h"),
        "best_orbit_conflict_score": best_int("best_orbit_conflict_score"),
        "best_orbit_best_child_h": best_int("best_orbit_best_child_h"),
        "best_orbit_escape_moves": best_int("best_orbit_escape_moves"),
        "best_orbit_conflict_moves": best_int("best_orbit_conflict_moves"),
        "latest_gpu_event": latest_gpu.get("gpu_event") if latest_gpu else None,
        "latest_gpu_batch": latest_gpu.get("gpu_batch") if latest_gpu else None,
        "latest_gpu_window_ms": latest_gpu.get("gpu_window_ms") if latest_gpu else None,
        "logs": active[:12],
    }


def is_master_campaign_log(path: Path) -> bool:
    if path.suffix.lower() != ".log":
        return False
    if CHUNK_LOG_RE.match(path.name) or CHUNK_PROGRESS_LOG_RE.match(path.name):
        return False
    try:
        text = head_text(path, 32 * 1024)
    except OSError:
        return False
    return "campaign purpose=search_for_stronger_lower_bound" in text


def discover_latest_campaign(root: Path, max_logs: int = 40) -> dict[str, Any] | None:
    log_dir = root / "data" / "logs"
    if not log_dir.exists():
        return None

    newest_campaign: dict[str, Any] | None = None
    for path in newest_files(log_dir, "*.log", max_logs):
        if not is_master_campaign_log(path):
            continue
        try:
            stat = path.stat()
            header = head_text(path, 32 * 1024)
            tail = tail_text(path, MAX_TAIL_BYTES)
            text = tail if stat.st_size <= MAX_TAIL_BYTES else f"{header}\n{tail}"
        except OSError:
            continue

        campaign: dict[str, Any] = {
            "path": rel_path(path, root),
            "mtime": utc_iso(stat.st_mtime),
            "mtime_epoch": stat.st_mtime,
            "status": "unknown",
            "chunks_done": 0,
            "chunks_skipped": 0,
            "chunks_started": 0,
            "latest_chunk": None,
            "probe_runs": 0,
            "probe_done": 0,
        }
        chunk_states: dict[int, str] = {}
        latest_chunk = 0

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line.startswith("campaign name="):
                fields = parse_key_values(line)
                if "name" in fields:
                    campaign["run_name"] = fields["name"]
                if "started" in fields:
                    campaign["started"] = fields["started"]
                    campaign["started_epoch"] = parse_iso_epoch(fields["started"])
                    campaign["status"] = "running"
                if "finished" in fields:
                    campaign["finished"] = fields["finished"]
                    campaign["finished_epoch"] = parse_iso_epoch(fields["finished"])
                    campaign["status"] = "finished"
            elif line.startswith("campaign chunks="):
                campaign.update(parse_key_values(line))
            elif line.startswith("campaign evaluations_per_chunk="):
                campaign.update(parse_key_values(line))
            elif line.startswith("campaign probes "):
                probe_fields = parse_key_values(line)
                campaign["probes_enabled"] = probe_fields.get("enabled")
                campaign["probe_every_chunks"] = probe_fields.get("every_chunks")
                campaign["probe_top"] = probe_fields.get("top")
                campaign["probe_depth"] = probe_fields.get("depth")
            elif line.startswith("campaign probe_policy "):
                policy = parse_key_values(line)
                campaign["probe_skip_existing_proofs"] = policy.get("skip_existing_proofs")
                campaign["probe_min_h"] = policy.get("min_h")
                campaign["probe_min_edge"] = policy.get("min_edge")
                campaign["probe_min_bridge"] = policy.get("min_bridge")
                campaign["probe_min_bridge_pressure"] = policy.get("min_bridge_pressure")
                campaign["probe_min_center"] = policy.get("min_center")
                campaign["probe_min_center_pair"] = policy.get("min_center_pair")
                campaign["probe_min_orbit_conflict"] = policy.get("min_orbit_conflict")
                campaign["probe_max_orbit_escape_moves"] = policy.get("max_orbit_escape_moves")
            elif line.startswith("campaign ntfy_enabled="):
                ntfy = parse_key_values(line)
                campaign["ntfy_enabled"] = ntfy.get("ntfy_enabled")
                campaign["ntfy_topic"] = ntfy.get("ntfy_topic")
                campaign["ntfy_proof_thresholds"] = ntfy.get("ntfy_proof_thresholds")
            elif line.startswith("chunk_start "):
                fields = parse_key_values(line)
                chunk = fields.get("chunk")
                if isinstance(chunk, int):
                    chunk_states[chunk] = "running"
                    latest_chunk = max(latest_chunk, chunk)
                    campaign["latest_chunk_started"] = fields.get("started")
            elif line.startswith("chunk_done "):
                fields = parse_key_values(line)
                chunk = fields.get("chunk")
                if isinstance(chunk, int):
                    chunk_states[chunk] = "done"
                    latest_chunk = max(latest_chunk, chunk)
                    campaign["latest_chunk_finished"] = fields.get("finished")
            elif line.startswith("chunk_skip "):
                fields = parse_key_values(line)
                chunk = fields.get("chunk")
                if isinstance(chunk, int):
                    chunk_states[chunk] = "skipped"
                    latest_chunk = max(latest_chunk, chunk)
            elif line.startswith("probe_campaign_start "):
                campaign["probe_runs"] = int(campaign.get("probe_runs", 0)) + 1
                campaign["latest_probe_start"] = parse_key_values(line).get("started")
            elif line.startswith("probe_campaign_done "):
                campaign["probe_done"] = int(campaign.get("probe_done", 0)) + 1
                campaign["latest_probe_done"] = parse_key_values(line).get("finished")

        campaign["chunks_done"] = sum(1 for state in chunk_states.values() if state == "done")
        campaign["chunks_skipped"] = sum(1 for state in chunk_states.values() if state == "skipped")
        campaign["chunks_started"] = len(chunk_states)
        campaign["latest_chunk"] = latest_chunk or None
        observed_finished = campaign["chunks_done"] + campaign["chunks_skipped"]
        start_chunk = campaign.get("start_chunk")
        if isinstance(start_chunk, int) and latest_chunk >= start_chunk:
            latest_state = chunk_states.get(latest_chunk)
            reached = latest_chunk - start_chunk + 1
            campaign["chunks_reached"] = reached
            campaign["chunks_finished_estimate"] = max(
                observed_finished,
                reached if latest_state in {"done", "skipped"} else max(0, reached - 1),
            )
        else:
            campaign["chunks_finished_estimate"] = observed_finished
        total_chunks = campaign.get("chunks")
        if isinstance(total_chunks, int) and total_chunks > 0:
            campaign["chunk_completion_percent"] = round(
                (int(campaign["chunks_finished_estimate"]) / total_chunks) * 100.0,
                2,
            )
        latest_probe_start_epoch = parse_iso_epoch(campaign.get("latest_probe_start"))
        latest_probe_done_epoch = parse_iso_epoch(campaign.get("latest_probe_done"))
        if (
            isinstance(latest_probe_start_epoch, float)
            and isinstance(latest_probe_done_epoch, float)
            and latest_probe_done_epoch >= latest_probe_start_epoch
        ):
            campaign["latest_probe_seconds"] = latest_probe_done_epoch - latest_probe_start_epoch
        campaign["active_recently"] = time.time() - stat.st_mtime <= RECENT_SECONDS
        if campaign.get("status") != "finished" and not campaign["active_recently"]:
            campaign["status"] = "stale"

        if newest_campaign is None or stat.st_mtime > float(newest_campaign.get("mtime_epoch", 0.0)):
            newest_campaign = campaign

    return newest_campaign


def chunk_log_records(root: Path) -> list[dict[str, Any]]:
    log_dir = root / "data" / "logs"
    if not log_dir.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in log_dir.glob("*_chunk_*.log"):
        if path.name.endswith(".progress.log"):
            continue
        match = CHUNK_LOG_RE.match(path.name)
        if not match:
            continue
        try:
            stat = path.stat()
        except OSError:
            continue
        records.append(
            {
                "run_name": match.group("run"),
                "chunk": int(match.group("chunk")),
                "name": path.name.removesuffix(".log"),
                "path": rel_path(path, root),
                "bytes": stat.st_size,
                "mtime": utc_iso(stat.st_mtime),
                "mtime_epoch": stat.st_mtime,
            }
        )
    records.sort(key=lambda item: (float(item.get("mtime_epoch", 0.0)), int(item.get("chunk", 0))), reverse=True)
    return records


def count_chunk_logs(root: Path) -> int:
    log_dir = root / "data" / "logs"
    if not log_dir.exists():
        return 0
    return sum(
        1
        for path in log_dir.glob("*_chunk_*.log")
        if not path.name.endswith(".progress.log") and CHUNK_LOG_RE.match(path.name)
    )


def discover_chunk_runs(root: Path) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    for record in chunk_log_records(root):
        run_name = str(record["run_name"])
        group = groups.setdefault(
            run_name,
            {
                "run_name": run_name,
                "chunks": 0,
                "latest_chunk": 0,
                "latest_update": None,
                "latest_mtime_epoch": 0.0,
                "bytes": 0,
            },
        )
        group["chunks"] += 1
        group["latest_chunk"] = max(int(group["latest_chunk"]), int(record["chunk"]))
        group["bytes"] += int(record.get("bytes", 0))
        mtime_epoch = float(record.get("mtime_epoch", 0.0))
        if mtime_epoch > float(group.get("latest_mtime_epoch", 0.0)):
            group["latest_mtime_epoch"] = mtime_epoch
            group["latest_update"] = record.get("mtime")
    out = list(groups.values())
    out.sort(key=lambda item: float(item.get("latest_mtime_epoch", 0.0)), reverse=True)
    return out


def read_master_chunk_events(root: Path, run_name: str) -> dict[int, dict[str, Any]]:
    master_log = root / "data" / "logs" / f"{run_name}.log"
    events: dict[int, dict[str, Any]] = {}
    if not master_log.exists():
        return events
    try:
        with master_log.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not (
                    line.startswith("chunk_start ")
                    or line.startswith("chunk_done ")
                    or line.startswith("chunk_skip ")
                ):
                    continue
                fields = parse_key_values(line)
                chunk = fields.get("chunk")
                if not isinstance(chunk, int):
                    continue
                event = events.setdefault(chunk, {"master_log": rel_path(master_log, root)})
                if line.startswith("chunk_start "):
                    event["start"] = fields
                    event["started"] = fields.get("started")
                    event["started_epoch"] = parse_iso_epoch(fields.get("started"))
                    event["status"] = "running"
                    event["seed"] = fields.get("seed")
                elif line.startswith("chunk_done "):
                    event["done"] = fields
                    event["finished"] = fields.get("finished")
                    event["finished_epoch"] = parse_iso_epoch(fields.get("finished"))
                    event["status"] = "done"
                elif line.startswith("chunk_skip "):
                    event["skip"] = fields
                    event["status"] = "skipped"
                    event["skip_reason"] = fields.get("reason")
    except OSError:
        return events
    return events


def existing_file_stat(path: Path, root: Path) -> dict[str, Any] | None:
    try:
        if path.exists() and path.is_file():
            return file_stat(path, root)
    except OSError:
        return None
    return None


def discover_chunks(
    root: Path,
    run_name: str | None = None,
    limit: int = DEFAULT_CHUNK_LIMIT,
    offset: int = 0,
) -> dict[str, Any]:
    all_records = chunk_log_records(root)
    runs = discover_chunk_runs(root)
    records = [
        record for record in all_records
        if not run_name or record["run_name"] == run_name
    ]
    total = len(records)
    page = records[offset: offset + limit]
    master_cache: dict[str, dict[int, dict[str, Any]]] = {}
    chunks: list[dict[str, Any]] = []
    now = time.time()

    for record in page:
        current_run = str(record["run_name"])
        chunk = int(record["chunk"])
        name = str(record["name"])
        master_events = master_cache.setdefault(current_run, read_master_chunk_events(root, current_run))
        event = master_events.get(chunk, {})
        done = event.get("done", {}) if isinstance(event.get("done"), dict) else {}

        log_path = root / str(record["path"]).replace("/", os.sep)
        progress_path = artifact_path(
            root,
            done.get("progress_log"),
            root / "data" / "logs" / f"{name}.progress.log",
        )
        candidate_path = artifact_path(
            root,
            done.get("candidates"),
            root / "data" / "candidates" / f"{name}.jsonl",
        )
        proof_path = artifact_path(
            root,
            done.get("proofs"),
            root / "data" / "proofs" / f"{name}.jsonl",
        )
        case_path = artifact_path(
            root,
            done.get("cases"),
            root / "tests" / "cases" / f"{name}.txt",
        )

        paths = {
            "log": existing_file_stat(log_path, root),
            "progress_log": existing_file_stat(progress_path, root),
            "candidates": existing_file_stat(candidate_path, root),
            "proofs": existing_file_stat(proof_path, root),
            "cases": existing_file_stat(case_path, root),
        }
        latest_update_epoch = max(
            [
                float(record.get("mtime_epoch", 0.0)),
                *[
                    float(item.get("mtime_epoch", 0.0))
                    for item in paths.values()
                    if isinstance(item, dict)
                ],
            ]
        )

        progress = candidate_progress_from_log(progress_path, root) if paths["progress_log"] else None
        candidate_report = scan_candidate_report(candidate_path, root) if paths["candidates"] else None
        proof_report = parse_jsonl_report(proof_path, root, "proof") if paths["proofs"] else None
        candidate_summary = (
            candidate_report.get("summary", {})
            if isinstance(candidate_report, dict) and isinstance(candidate_report.get("summary"), dict)
            else {}
        )
        proof_summary = (
            proof_report.get("summary", {})
            if isinstance(proof_report, dict) and isinstance(proof_report.get("summary"), dict)
            else {}
        )
        best_candidate = (
            candidate_report.get("best")
            if isinstance(candidate_report, dict) and isinstance(candidate_report.get("best"), dict)
            else {}
        )

        started_epoch = event.get("started_epoch")
        finished_epoch = event.get("finished_epoch")
        wall_seconds = (
            finished_epoch - started_epoch
            if isinstance(started_epoch, float) and isinstance(finished_epoch, float)
            else None
        )
        elapsed_ms = progress.get("elapsed_ms") if isinstance(progress, dict) else None
        search_seconds = elapsed_ms / 1000.0 if isinstance(elapsed_ms, int) else None
        verify_seconds = (
            max(0.0, wall_seconds - search_seconds)
            if isinstance(wall_seconds, float) and isinstance(search_seconds, float)
            else None
        )

        evaluated = (
            progress.get("evaluated")
            if isinstance(progress, dict) and isinstance(progress.get("evaluated"), int)
            else candidate_summary.get("samples")
        )
        evals_per_second = None
        if isinstance(evaluated, int) and isinstance(search_seconds, float) and search_seconds > 0:
            evals_per_second = evaluated / search_seconds

        status = str(event.get("status", "incomplete"))
        if status == "running" and (now - latest_update_epoch) > RECENT_SECONDS:
            status = "stale"
        if status == "incomplete" and paths["candidates"] and paths["proofs"]:
            status = "done"
        if (
            isinstance(candidate_report, dict)
            and candidate_report.get("errors")
            or isinstance(proof_report, dict)
            and proof_report.get("errors")
        ):
            status = "error"

        chunks.append(
            {
                "run_name": current_run,
                "chunk": chunk,
                "name": name,
                "status": status,
                "skip_reason": event.get("skip_reason"),
                "seed": event.get("seed"),
                "started": event.get("started"),
                "finished": event.get("finished"),
                "started_epoch": started_epoch,
                "finished_epoch": finished_epoch,
                "wall_seconds": wall_seconds,
                "search_seconds": search_seconds,
                "verify_seconds": verify_seconds,
                "latest_update": utc_iso(latest_update_epoch),
                "latest_mtime_epoch": latest_update_epoch,
                "evaluated": evaluated,
                "total": progress.get("total") if isinstance(progress, dict) else candidate_summary.get("samples"),
                "unique_states": (
                    progress.get("unique_states")
                    if isinstance(progress, dict)
                    else candidate_summary.get("unique_states")
                ),
                "kept": (
                    progress.get("kept")
                    if isinstance(progress, dict)
                    else candidate_summary.get("kept", candidate_report.get("rows") if isinstance(candidate_report, dict) else None)
                ),
                "evaluations_per_second": evals_per_second,
                "best": {
                    "h": (
                        progress.get("best_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("initial_h")
                    ),
                    "edge_h": (
                        progress.get("best_edge_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("edge_h")
                    ),
                    "center_h": (
                        progress.get("best_center_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("center_h")
                    ),
                    "center_pair_h": (
                        progress.get("best_center_pair_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("center_pair_h")
                    ),
                    "center0_h": (
                        progress.get("best_center0_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("center0_h")
                    ),
                    "center1_h": (
                        progress.get("best_center1_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("center1_h")
                    ),
                    "bridge_h": (
                        progress.get("best_bridge_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("center_bridge_h", best_candidate.get("bridge_h"))
                    ),
                    "orbit_conflict_score": (
                        progress.get("best_orbit_conflict_score")
                        if isinstance(progress, dict)
                        else best_candidate.get("orbit_conflict_score")
                    ),
                    "orbit_best_child_h": (
                        progress.get("best_orbit_best_child_h")
                        if isinstance(progress, dict)
                        else best_candidate.get("orbit_best_child_h")
                    ),
                    "orbit_escape_moves": (
                        progress.get("best_orbit_escape_moves")
                        if isinstance(progress, dict)
                        else best_candidate.get("orbit_escape_moves")
                    ),
                    "orbit_conflict_moves": (
                        progress.get("best_orbit_conflict_moves")
                        if isinstance(progress, dict)
                        else best_candidate.get("orbit_conflict_moves")
                    ),
                    "macro_applied": (
                        progress.get("best_macro_applied")
                        if isinstance(progress, dict)
                        else best_candidate.get("macro_applied")
                    ),
                    "macro_length": best_candidate.get("macro_length"),
                    "sample": (
                        progress.get("best_sample")
                        if isinstance(progress, dict)
                        else best_candidate.get("sample")
                    ),
                },
                "candidate_summary": {
                    key: candidate_summary.get(key)
                    for key in (
                        "mode",
                        "samples",
                        "restarts",
                        "active_walks",
                        "steps",
                        "neighbors_per_step",
                        "beam_neighbors_per_step",
                        "gpu_target_batch",
                        "gpu_prefilter_factor",
                        "gpu_batches",
                        "gpu_rank_mutation_candidates",
                        "gpu_rank_mutation_avg_batch",
                        "gpu_rank_mutation_window_ms",
                        "gpu_rank_mutation_wait_ms",
                        "bridge_lookups_cpu",
                        "bridge_lookups_gpu",
                        "orbit_conflict_scoring",
                        "orbit_conflict_scored",
                        "orbit_conflict_child_scores",
                        "macro_mutation_rate",
                        "macro_count",
                        "macro_mutation_attempts",
                        "macro_mutation_candidates",
                        "macro_mutation_skipped_boundary",
                    )
                    if key in candidate_summary
                },
                "proof": {
                    "rows": proof_report.get("rows") if isinstance(proof_report, dict) else None,
                    "passed": proof_summary.get("passed"),
                    "failed": proof_summary.get("failed"),
                    "found_count": proof_report.get("found_count") if isinstance(proof_report, dict) else None,
                    "max_proved_no_solution_through": (
                        proof_report.get("max_proved_no_solution_through")
                        if isinstance(proof_report, dict)
                        else None
                    ),
                    "certified_lower_bound": (
                        proof_report.get("certified_lower_bound")
                        if isinstance(proof_report, dict)
                        else None
                    ),
                    "total_nodes": proof_report.get("total_nodes") if isinstance(proof_report, dict) else None,
                    "total_time_ms": proof_report.get("total_time_ms") if isinstance(proof_report, dict) else None,
                    "nodes_per_second": proof_report.get("nodes_per_second") if isinstance(proof_report, dict) else None,
                    "gpu_ida_nodes": proof_report.get("gpu_ida_nodes") if isinstance(proof_report, dict) else None,
                    "gpu_ida_ms": proof_report.get("gpu_ida_ms") if isinstance(proof_report, dict) else None,
                    "gpu_ida_nodes_per_second": proof_report.get("gpu_ida_nodes_per_second") if isinstance(proof_report, dict) else None,
                    "gpu_ida_batches": proof_report.get("gpu_ida_batches") if isinstance(proof_report, dict) else None,
                    "gpu_ida_queue_wait_ms": proof_report.get("gpu_ida_queue_wait_ms") if isinstance(proof_report, dict) else None,
                    "gpu_ida_node_percent": proof_report.get("gpu_ida_node_percent") if isinstance(proof_report, dict) else None,
                    "gpu_prefix_score_ms": proof_report.get("gpu_prefix_score_ms") if isinstance(proof_report, dict) else None,
                },
                "paths": paths,
                "errors": (
                    (candidate_report.get("errors") if isinstance(candidate_report, dict) else [])
                    + (proof_report.get("errors") if isinstance(proof_report, dict) else [])
                ),
            }
        )

    return {
        "runs": runs,
        "run": run_name,
        "chunks": chunks,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def discover_log_items(root: Path, limit: int = DEFAULT_LOG_LIST_LIMIT) -> list[dict[str, Any]]:
    log_dir = root / "data" / "logs"
    return [file_stat(path, root) for path in newest_files(log_dir, "*.log", limit)]


def discover_logs(
    root: Path,
    selected: str | None = None,
    limit: int = DEFAULT_LOG_LIST_LIMIT,
    tail_bytes: int = TAIL_BYTES,
) -> dict[str, Any]:
    log_dir = root / "data" / "logs"
    files = newest_files(log_dir, "*.log", limit)
    items = [file_stat(path, root) for path in files]
    result: dict[str, Any] = {"logs": items}
    if selected:
        selected_path = (root / selected).resolve()
        try:
            selected_path.relative_to(root.resolve())
        except ValueError:
            result["tail_error"] = "log path must stay under repository root"
            return result
        if selected_path.exists() and selected_path.suffix == ".log":
            result["selected"] = file_stat(selected_path, root)
            result["tail"] = tail_text(selected_path, tail_bytes)
        else:
            result["tail_error"] = "log not found"
    elif files:
        result["selected"] = file_stat(files[0], root)
        result["tail"] = tail_text(files[0], tail_bytes)
    return result


def command_arg(command: str, name: str) -> str | None:
    pattern = rf"(?:^|\s){re.escape(name)}(?:=|\s+)(\"[^\"]+\"|'[^']+'|\S+)"
    match = re.search(pattern, command)
    if not match:
        return None
    return match.group(1).strip("\"'")


def proof_activity_from_command(command: str) -> dict[str, Any] | None:
    proof_path = command_arg(command, "--proof-out")
    case_path = command_arg(command, "--cases")
    checkpoint_path = command_arg(command, "--checkpoint-out")
    metrics_path = command_arg(command, "--metrics-out")
    if not checkpoint_path and proof_path:
        checkpoint_path = proof_path + ".checkpoint.jsonl"
    if not metrics_path and proof_path:
        metrics_path = proof_path + ".metrics.jsonl"
    if not proof_path and not case_path:
        return None
    proof_name = Path(proof_path).name if proof_path else None
    case_name = Path(case_path).name if case_path else None
    depth = None
    for value in (proof_name, case_name):
        if not value:
            continue
        match = re.search(r"lower(\d+)", value)
        if match:
            depth = int(match.group(1)) - 1
            break
    return {
        "proof_path": proof_path,
        "proof_name": proof_name,
        "case_path": case_path,
        "case_name": case_name,
        "checkpoint_path": checkpoint_path,
        "metrics_path": metrics_path,
        "depth": depth,
        "certifies_lower_bound": depth + 1 if isinstance(depth, int) else None,
    }


def attach_checkpoint_activity(processes: list[dict[str, Any]], root: Path) -> list[dict[str, Any]]:
    latest_checkpoints = discover_verifier_checkpoints(root, 2)
    latest_checkpoint = latest_checkpoints[0] if latest_checkpoints else None
    latest_metrics_items = discover_verifier_metrics(root, 2)
    latest_metrics = latest_metrics_items[0] if latest_metrics_items else None
    for process in processes:
        activity = process.get("proof_activity")
        if not isinstance(activity, dict):
            if latest_checkpoint and "fto_verify_cases" in str(process.get("name", "")):
                process["proof_activity"] = {
                    "proof_name": f"{latest_checkpoint.get('name')}.jsonl" if latest_checkpoint.get("name") else None,
                    "checkpoint_path": latest_checkpoint.get("path"),
                    "depth": latest_checkpoint.get("active_depth"),
                    "certifies_lower_bound": latest_checkpoint.get("certified_lower_bound"),
                    "checkpoint": latest_checkpoint,
                    "metrics": latest_metrics,
                }
            continue
        checkpoint_path = activity.get("checkpoint_path")
        if not isinstance(checkpoint_path, str) or not checkpoint_path:
            continue
        raw = Path(checkpoint_path.replace("\\", os.sep))
        path = raw if raw.is_absolute() else root / raw
        checkpoint = parse_verifier_checkpoint(path, root)
        if checkpoint:
            activity["checkpoint"] = checkpoint
        metrics_path = activity.get("metrics_path")
        if isinstance(metrics_path, str) and metrics_path:
            raw_metrics = Path(metrics_path.replace("\\", os.sep))
            metrics_file = raw_metrics if raw_metrics.is_absolute() else root / raw_metrics
            metrics = parse_verifier_metrics(metrics_file, root)
            if metrics:
                activity["metrics"] = metrics
    return processes


def windows_processes() -> list[dict[str, Any]]:
    process_pattern = (
        "fto_(tool|find_candidates|center_bridge_pdb|verify_cases|handoff_manifest|extract_cases)"
        "|run_lower_bound_campaign_3050\\.ps1"
        "|run_parallel_multiday_3050\\.ps1"
        "|run_multiday_3050\\.ps1"
        "|run_overnight_3050\\.ps1"
        "|probe_top_candidates\\.ps1"
        "|watch_candidate_logs\\.ps1"
        "|watch_heuristic_ntfy\\.ps1"
    )
    command = [
        "powershell",
        "-NoProfile",
        "-Command",
        (
            "Get-CimInstance Win32_Process | "
            f"Where-Object {{ $_.Name -match '^fto_.*\\.exe$' -or $_.CommandLine -match '{process_pattern}' }} | "
            "Select-Object ProcessId,Name,CommandLine,CreationDate | ConvertTo-Json -Compress"
        ),
    ]
    try:
        text = subprocess.check_output(command, text=True, stderr=subprocess.DEVNULL, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return []
    if not text.strip():
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        data = [data]
    out = []
    for item in data:
        name = str(item.get("Name", ""))
        cmd = str(item.get("CommandLine", ""))
        haystack = name + " " + cmd
        if not any(needle in haystack for needle in FTO_PROCESS_NAMES + FTO_SCRIPT_NAMES):
            continue
        process = {
            "pid": item.get("ProcessId"),
            "name": name,
            "command": cmd,
            "started": item.get("CreationDate"),
        }
        proof_activity = proof_activity_from_command(cmd)
        if proof_activity:
            process["proof_activity"] = proof_activity
        out.append(process)
    return out


def posix_processes() -> list[dict[str, Any]]:
    try:
        text = subprocess.check_output(
            ["ps", "-eo", "pid=,comm=,args="],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    for line in text.splitlines():
        cleaned = line.strip()
        if not any(name in cleaned for name in FTO_PROCESS_NAMES + FTO_SCRIPT_NAMES):
            continue
        parts = cleaned.split(None, 2)
        if len(parts) < 2:
            continue
        cmd = parts[2] if len(parts) > 2 else parts[1]
        process = {
            "pid": int(parts[0]) if parts[0].isdigit() else parts[0],
            "name": parts[1],
            "command": cmd,
            "started": None,
        }
        proof_activity = proof_activity_from_command(cmd)
        if proof_activity:
            process["proof_activity"] = proof_activity
        out.append(process)
    return out


def discover_processes(root: Path = ROOT) -> list[dict[str, Any]]:
    if os.name == "nt":
        return attach_checkpoint_activity(windows_processes(), root)
    return attach_checkpoint_activity(posix_processes(), root)


def parse_manifest(root: Path) -> dict[str, Any] | None:
    path = root / "data" / "handoff_manifest.txt"
    if not path.exists():
        return None
    summary: dict[str, Any] = file_stat(path, root)
    try:
        with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if line.startswith("artifact_count=") or line.startswith("total_bytes=") or line.startswith("warnings=") or line.startswith("failed="):
                    key, value = line.split("=", 1)
                    summary[key] = parse_scalar(value)
                elif line.startswith("cuda_device "):
                    device: dict[str, Any] = {}
                    for key, value in re.findall(r"(\w+)=(\"[^\"]*\"|[^\s]+)", line):
                        device[key] = parse_scalar(value)
                    summary.setdefault("cuda_devices", []).append(device)
    except OSError as exc:
        summary["error"] = str(exc)
    return summary


def api_overview(root: Path) -> dict[str, Any]:
    checkpoints = discover_checkpoints(root)
    pdbs = discover_pdbs(root)
    logs = discover_log_items(root)
    processes = discover_processes(root)
    candidate_progress_total = discover_candidate_progress(root)
    campaign = discover_latest_campaign(root)
    verifier_checkpoints = discover_verifier_checkpoints(root, 20)
    verifier_metrics = discover_verifier_metrics(root, 20)
    candidate_report_count = count_files(root / "data" / "candidates", "*.jsonl")
    proof_report_count = len([p for p in (root / "data" / "proofs").glob("*.jsonl") if is_proof_report_path(p)])
    chunk_count = count_chunk_logs(root)
    report_paths = newest_files(root / "data" / "candidates", "*.jsonl", 20)
    report_paths += [p for p in newest_files(root / "data" / "proofs", "*.jsonl", 20) if is_proof_report_path(p)]
    report_paths += [root / item["path"] for item in verifier_checkpoints if isinstance(item.get("path"), str)]
    report_paths += [root / item["path"] for item in verifier_metrics if isinstance(item.get("path"), str)]
    manifest_path = root / "data" / "handoff_manifest.txt"
    watched_paths = [root / item["path"] for item in checkpoints + pdbs + logs]
    watched_paths += report_paths
    if manifest_path.exists():
        watched_paths.append(manifest_path)
    latest = newest_mtime(watched_paths)
    recent_activity = latest is not None and time.time() - latest <= RECENT_SECONDS
    edge_pdbs = [item for item in pdbs if item.get("pdb_kind") == "edge"]
    bridge_pdbs = [item for item in pdbs if item.get("pdb_kind") == "center_bridge"]
    latest_edge = checkpoints[0] if checkpoints else (edge_pdbs[0] if edge_pdbs else None)
    return {
        "root": str(root),
        "generated_at": utc_iso(time.time()),
        "active": bool(processes) or recent_activity,
        "active_reason": "process" if processes else ("recent artifact update" if recent_activity else "idle"),
        "counts": {
            "processes": len(processes),
            "checkpoints": len(checkpoints),
            "verifier_checkpoints": len(verifier_checkpoints),
            "verifier_metrics": len(verifier_metrics),
            "pdbs": len(pdbs),
            "bridge_pdbs": len(bridge_pdbs),
            "candidate_reports": candidate_report_count,
            "proof_reports": proof_report_count,
            "chunks": chunk_count,
            "logs": len(logs),
        },
        "latest_update": utc_iso(latest),
        "latest_checkpoint": checkpoints[0] if checkpoints else None,
        "latest_verifier_checkpoint": verifier_checkpoints[0] if verifier_checkpoints else None,
        "latest_verifier_metrics": verifier_metrics[0] if verifier_metrics else None,
        "latest_pdb": pdbs[0] if pdbs else None,
        "latest_bridge_pdb": bridge_pdbs[0] if bridge_pdbs else None,
        "latest_edge": latest_edge,
        "latest_log": logs[0] if logs else None,
        "processes": processes,
        "candidate_progress_total": candidate_progress_total,
        "campaign": campaign,
        "proof_summary": cached_proof_summary(root),
    }


class MonitorHandler(BaseHTTPRequestHandler):
    root = ROOT
    static_dir = STATIC_DIR

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> bool:
        data = json.dumps(payload, indent=2).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except CLIENT_DISCONNECT_ERRORS:
            self.close_connection = True
            return False
        return True

    def send_static(self, request_path: str) -> None:
        if request_path in {"", "/"}:
            request_path = "/index.html"
        target = (self.static_dir / request_path.lstrip("/")).resolve()
        try:
            target.relative_to(self.static_dir.resolve())
        except ValueError:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        if not target.exists() or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        data = target.read_bytes()
        try:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except CLIENT_DISCONNECT_ERRORS:
            self.close_connection = True

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            if parsed.path == "/api/overview":
                self.send_json(api_overview(self.root))
            elif parsed.path == "/api/processes":
                self.send_json({"processes": discover_processes(self.root), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/checkpoints":
                limit = query_int(query, "limit", 20, minimum=1, maximum=200)
                self.send_json({"checkpoints": discover_checkpoints(self.root)[:limit], "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/pdbs":
                limit = query_int(query, "limit", 20, minimum=1, maximum=200)
                self.send_json({"pdbs": discover_pdbs(self.root)[:limit], "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/reports":
                limit = query_int(query, "limit", DEFAULT_REPORT_LIMIT, minimum=1, maximum=500)
                self.send_json({**discover_reports(self.root, limit), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/proofs":
                limit = query_int(query, "limit", DEFAULT_REPORT_LIMIT, minimum=1, maximum=100)
                offset = query_int(query, "offset", 0, minimum=0, maximum=1_000_000)
                self.send_json({**discover_proof_reports(self.root, limit, offset), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/proof-summary":
                self.send_json({"proof_summary": cached_proof_summary(self.root), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/candidate-runs":
                limit = query_int(query, "limit", DEFAULT_CANDIDATE_RUN_SCAN_LIMIT, minimum=1, maximum=1000)
                self.send_json({"candidate_runs": discover_candidate_runs(self.root, limit), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/chunks":
                limit = query_int(query, "limit", DEFAULT_CHUNK_LIMIT, minimum=1, maximum=50)
                offset = query_int(query, "offset", 0, minimum=0, maximum=1_000_000)
                run_name = query.get("run", [None])[0] or None
                self.send_json({**discover_chunks(self.root, run_name, limit, offset), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/manifest":
                self.send_json({"manifest": parse_manifest(self.root), "generated_at": utc_iso(time.time())})
            elif parsed.path == "/api/logs":
                selected = query.get("path", [None])[0]
                limit = query_int(query, "limit", DEFAULT_LOG_LIST_LIMIT, minimum=1, maximum=500)
                tail_bytes = query_int(query, "tail_bytes", 32 * 1024, minimum=4 * 1024, maximum=MAX_TAIL_BYTES)
                self.send_json({**discover_logs(self.root, selected, limit, tail_bytes), "generated_at": utc_iso(time.time())})
            elif parsed.path.startswith("/api/"):
                self.send_json({"error": "unknown endpoint"}, HTTPStatus.NOT_FOUND)
            else:
                self.send_static(parsed.path)
        except CLIENT_DISCONNECT_ERRORS:
            self.close_connection = True
        except Exception as exc:  # Keep the monitor alive even if one artifact is malformed.
            self.send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only LAN monitor for FTO solver artifacts.")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address. Default: 0.0.0.0")
    parser.add_argument("--port", type=int, default=8765, help="Bind port. Default: 8765")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root to monitor.")
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.exists():
        parser.error(f"--root does not exist: {root}")

    MonitorHandler.root = root
    MonitorHandler.static_dir = STATIC_DIR

    server = ThreadingHTTPServer((args.host, args.port), MonitorHandler)
    print(f"FTO web monitor serving {root} at http://{args.host}:{args.port}/")
    print("Read-only monitor: launch solver jobs from your terminal as usual.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping monitor.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
