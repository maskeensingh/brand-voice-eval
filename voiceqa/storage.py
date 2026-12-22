"""Lightweight SQLite persistence designed for future multi-tenancy."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "voiceqa.db"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Storage:
    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS lint_runs (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL DEFAULT 'default',
                    brand_slug TEXT NOT NULL,
                    brand_version TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    draft TEXT NOT NULL,
                    facts_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    overall_score REAL NOT NULL,
                    factuality_score REAL NOT NULL,
                    passed INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_lint_brand_created
                    ON lint_runs (tenant_id, brand_slug, created_at DESC);

                CREATE TABLE IF NOT EXISTS benchmark_runs (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL DEFAULT 'default',
                    brand_slug TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    name TEXT NOT NULL,
                    dataset_sha256 TEXT NOT NULL,
                    summary_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_bench_brand_created
                    ON benchmark_runs (tenant_id, brand_slug, created_at DESC);

                CREATE TABLE IF NOT EXISTS human_ratings (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL DEFAULT 'default',
                    benchmark_id TEXT NOT NULL,
                    case_id TEXT NOT NULL,
                    candidate_label TEXT NOT NULL,
                    rater_id TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    criterion_scores_json TEXT NOT NULL DEFAULT '{}',
                    factuality_ok INTEGER NOT NULL,
                    copied_facts_verbatim INTEGER NOT NULL DEFAULT 0,
                    notes TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );
                """
            )
            # Safe idempotent migration for pre-existing local DBs
            cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(human_ratings)").fetchall()
            }
            if "criterion_scores_json" not in cols:
                conn.execute(
                    "ALTER TABLE human_ratings ADD COLUMN criterion_scores_json TEXT NOT NULL DEFAULT '{}'"
                )
            if "copied_facts_verbatim" not in cols:
                conn.execute(
                    "ALTER TABLE human_ratings ADD COLUMN copied_facts_verbatim INTEGER NOT NULL DEFAULT 0"
                )

    def save_lint_run(
        self,
        brand_slug: str,
        brand_version: str,
        draft: str,
        facts: list[str],
        result: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        run_id = uuid.uuid4().hex[:12]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO lint_runs (
                    id, tenant_id, brand_slug, brand_version, created_at,
                    draft, facts_json, result_json, overall_score, factuality_score, passed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    tenant_id,
                    brand_slug,
                    brand_version,
                    _now(),
                    draft,
                    json.dumps(facts),
                    json.dumps(result),
                    float(result["overall_score"]),
                    float(result["factuality_score"]),
                    int(bool(result["passed"])),
                ),
            )
        return run_id

    def list_lint_runs(
        self,
        brand_slug: str | None = None,
        limit: int = 25,
        tenant_id: str = "default",
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM lint_runs WHERE tenant_id = ?"
        params: list[Any] = [tenant_id]
        if brand_slug:
            query += " AND brand_slug = ?"
            params.append(brand_slug)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [
            {
                "id": r["id"],
                "brand_slug": r["brand_slug"],
                "brand_version": r["brand_version"],
                "created_at": r["created_at"],
                "draft": r["draft"],
                "facts": json.loads(r["facts_json"]),
                "result": json.loads(r["result_json"]),
                "overall_score": r["overall_score"],
                "factuality_score": r["factuality_score"],
                "passed": bool(r["passed"]),
            }
            for r in rows
        ]

    def save_benchmark_run(
        self,
        brand_slug: str,
        name: str,
        dataset_sha256: str,
        summary: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        run_id = uuid.uuid4().hex[:12]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO benchmark_runs (
                    id, tenant_id, brand_slug, created_at, name, dataset_sha256, summary_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    tenant_id,
                    brand_slug,
                    _now(),
                    name,
                    dataset_sha256,
                    json.dumps(summary),
                ),
            )
        return run_id

    def list_benchmark_runs(
        self,
        brand_slug: str | None = None,
        limit: int = 20,
        tenant_id: str = "default",
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM benchmark_runs WHERE tenant_id = ?"
        params: list[Any] = [tenant_id]
        if brand_slug:
            query += " AND brand_slug = ?"
            params.append(brand_slug)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [
            {
                "id": r["id"],
                "brand_slug": r["brand_slug"],
                "created_at": r["created_at"],
                "name": r["name"],
                "dataset_sha256": r["dataset_sha256"],
                "summary": json.loads(r["summary_json"]),
            }
            for r in rows
        ]

    def save_human_rating(
        self,
        benchmark_id: str,
        case_id: str,
        candidate_label: str,
        rater_id: str,
        score: int,
        factuality_ok: bool,
        notes: str = "",
        criterion_scores: dict[str, int] | None = None,
        copied_facts_verbatim: bool = False,
        tenant_id: str = "default",
    ) -> str:
        if not 1 <= score <= 5:
            raise ValueError("Human score must be an integer between 1 and 5.")
        rating_id = uuid.uuid4().hex[:12]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO human_ratings (
                    id, tenant_id, benchmark_id, case_id, candidate_label,
                    rater_id, score, criterion_scores_json, factuality_ok,
                    copied_facts_verbatim, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rating_id,
                    tenant_id,
                    benchmark_id,
                    case_id,
                    candidate_label,
                    rater_id,
                    score,
                    json.dumps(criterion_scores or {}),
                    int(bool(factuality_ok)),
                    int(bool(copied_facts_verbatim)),
                    notes,
                    _now(),
                ),
            )
        return rating_id

    def list_human_ratings(
        self, benchmark_id: str, tenant_id: str = "default"
    ) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM human_ratings
                WHERE tenant_id = ? AND benchmark_id = ?
                ORDER BY created_at DESC
                """,
                (tenant_id, benchmark_id),
            ).fetchall()
        out = []
        for r in rows:
            item = dict(r)
            item["criterion_scores"] = json.loads(item.pop("criterion_scores_json", "{}") or "{}")
            item["factuality_ok"] = bool(item["factuality_ok"])
            item["copied_facts_verbatim"] = bool(item.get("copied_facts_verbatim", 0))
            out.append(item)
        return out
