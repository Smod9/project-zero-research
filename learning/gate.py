"""Offline, metadata-only training eligibility check. This never opens a source."""
import argparse
from collections import Counter
from hashlib import sha256
import ipaddress
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

LICENSES = frozenset({"CC0-1.0", "CC-BY-4.0", "PROJECT-CONSENTED"})
KEYS = frozenset({"id", "group", "source", "payload_sha256", "reviewed", "training_opt_in", "license"})
IDENT = re.compile(r"[a-z0-9][a-z0-9._-]{0,95}\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")
UNRESERVED = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~")


def canonical_source(value):
    """Accept bare HTTPS public-looking references, without making DNS/HTTP calls."""
    if not isinstance(value, str) or not value or len(value) > 2048:
        return None
    if not value.isascii() or any(ch.isspace() or ord(ch) < 32 for ch in value):
        return None
    if any(ch in value for ch in "\\?#") or re.search(r"%(?![0-9a-fA-F]{2})", value):
        return None
    try:
        url = urlsplit(value)
        host = (url.hostname or "").rstrip(".")
        if url.scheme != "https" or not host or "@" in url.netloc or url.port is not None:
            return None
        labels = host.split(".")
        if len(labels) < 2 or not all(HOST_LABEL.fullmatch(part) for part in labels):
            return None
        if labels[-1] in {"local", "localhost", "test", "internal", "invalid", "example", "onion", "lan", "home", "corp"} or labels[-1].isdigit():
            return None
        try:
            ipaddress.ip_address(host)
            return None
        except ValueError:
            pass
        # Reject ambiguous path separators, queries, and credentials in references.
        if re.search(r"%(?:2f|5c|3f|23|40|25|0[0-9a-f]|1[0-9a-f]|7f)", url.path, re.I):
            return None
        path = re.sub(r"%([0-9a-fA-F]{2})", lambda m: chr(int(m[1], 16)) if chr(int(m[1], 16)) in UNRESERVED else m[0].upper(), url.path)
        if any(part in {".", ".."} for part in path.split("/")) or "//" in path:
            return None
        return "https://" + host.removeprefix("www.") + (path.rstrip("/") or "/")
    except (ValueError, UnicodeError):
        return None


def token(value, pattern=IDENT):
    return isinstance(value, str) and bool(pattern.fullmatch(value))


def canonical_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def holdout_keys(holdouts):
    if not isinstance(holdouts, list) or not holdouts:
        raise ValueError("invalid or missing holdout registry")
    groups, sources = set(), set()
    for row in holdouts:
        if not isinstance(row, dict) or set(row) != {"group", "source"}:
            raise ValueError("invalid holdout registry")
        source = canonical_source(row["source"])
        if not token(row["group"]) or source is None:
            raise ValueError("invalid holdout registry")
        groups.add(row["group"])
        sources.add(source)
    return groups, sources


def manifest(candidates, holdouts):
    if not isinstance(candidates, list):
        raise ValueError("candidates must be a JSON array")
    held_groups, held_sources = holdout_keys(holdouts)
    entries, reasons = [], Counter()
    # Count across all rows, including rejected ones: ambiguity cannot opt one row in.
    dictionary_rows = [row for row in candidates if isinstance(row, dict)]
    seen_ids = Counter(r["id"] for r in dictionary_rows if token(r.get("id")))
    seen_sources = Counter(s for r in dictionary_rows if (s := canonical_source(r.get("source"))))
    seen_hashes = Counter(r["payload_sha256"] for r in dictionary_rows if token(r.get("payload_sha256"), DIGEST))
    for row in candidates:
        if not isinstance(row, dict) or set(row) != KEYS:
            reasons["invalid_schema"] += 1
            continue
        flags = set()
        if row["reviewed"] is not True:
            flags.add("not_reviewed")
        if row["training_opt_in"] is not True:
            flags.add("opt_in_missing")
        if not isinstance(row["license"], str) or row["license"] not in LICENSES:
            flags.add("license_not_allowed")
        rid, group, digest = (row[key] for key in ("id", "group", "payload_sha256"))
        source = canonical_source(row["source"])
        if not token(rid) or not token(group) or not token(digest, DIGEST):
            flags.add("invalid_metadata")
        if source is None:
            flags.add("source_not_public_form")
        if token(rid) and seen_ids[rid] > 1:
            flags.add("duplicate_id")
        if source and seen_sources[source] > 1:
            flags.add("duplicate_source")
        if token(digest, DIGEST) and seen_hashes[digest] > 1:
            flags.add("duplicate_payload")
        if token(group) and group in held_groups:
            flags.add("held_out_group")
        if source in held_sources:
            flags.add("held_out_source")
        if flags:
            reasons.update(flags)
        else:
            entries.append({**row, "source": source})
    entries.sort(key=canonical_json)
    scope = {"schema": 1, "license_allowlist": sorted(LICENSES), "entries": entries,
             "held_out_groups": sorted(held_groups), "held_out_sources": sorted(held_sources)}
    return {
        "manifest_schema": 1,
        "mode": "offline_dry_run_only",
        "input_count": len(candidates),
        "eligible_count": len(entries),
        "rejected_count": len(candidates) - len(entries),
        "rejection_reasons": dict(sorted(reasons.items())),
        "snapshot_sha256": sha256(canonical_json(scope)).hexdigest(),
    }


def no_duplicate_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError("duplicate JSON field")
        record[key] = value
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("holdouts", type=Path)
    args = parser.parse_args()
    try:
        with args.candidates.open(encoding="utf-8") as file:
            candidates = json.load(file, object_pairs_hook=no_duplicate_keys)
        with args.holdouts.open(encoding="utf-8") as file:
            holdouts = json.load(file, object_pairs_hook=no_duplicate_keys)
        out = manifest(candidates, holdouts)
    except (OSError, ValueError):
        parser.exit(2, "Eligibility gate stopped: unreadable or invalid input/holdout registry.\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
