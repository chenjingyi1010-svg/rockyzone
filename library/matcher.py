from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class MatchResult:
    references: list[dict[str, Any]]
    status: str
    tiers_used: list[str]
    message: str

    @property
    def file_paths(self) -> list[str]:
        return [entry["file_path"] for entry in self.references]


def match_reference_entries(
    entries: list[dict[str, Any]],
    mode: str,
    color: str,
    category: str,
    limit: int = 3,
) -> MatchResult:
    selected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    tiers_used: list[str] = []

    tiers = [
        ("mode+color+category", lambda e: e["mode"] == mode and e["color"] == color and e["category"] == category),
        ("mode+color", lambda e: e["mode"] == mode and e["color"] == color),
        ("mode", lambda e: e["mode"] == mode),
    ]

    for tier_name, predicate in tiers:
        candidates = sorted(
            (entry for entry in entries if predicate(entry) and entry["id"] not in seen_ids),
            key=lambda entry: entry["quality_score"],
            reverse=True,
        )
        if candidates:
            tiers_used.append(tier_name)
        for entry in candidates:
            selected.append(entry)
            seen_ids.add(entry["id"])
            if len(selected) >= limit:
                return MatchResult(
                    references=selected,
                    status="matched",
                    tiers_used=tiers_used,
                    message="matched enough references",
                )

    if selected:
        return MatchResult(
            references=selected,
            status="partial",
            tiers_used=tiers_used,
            message="fewer than requested references; continue with available same-mode references",
        )

    return MatchResult(
        references=[],
        status="manual_reference_required",
        tiers_used=[],
        message="no same-mode reference found; ask user to upload temporary references",
    )


def match_reference_paths(
    entries: list[dict[str, Any]],
    mode: str,
    color: str,
    category: str,
    limit: int = 3,
) -> MatchResult:
    return match_reference_entries(entries, mode, color, category, limit)
