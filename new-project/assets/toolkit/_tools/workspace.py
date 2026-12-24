"""Shared helpers: read .workspace.json and find this engagement's private folders."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / ".workspace.json"
REQUIRED = ("user", "private_root", "scratch_root", "client_docs_root")


class SetupError(Exception):
    pass


def load():
    """Return the config, or raise SetupError. Callers must stop on an error, never carry on."""
    if not CONFIG.is_file():
        raise SetupError(".workspace.json is missing. Copy .workspace.example.json and fill it in.")
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise SetupError(f".workspace.json is not valid JSON ({e}).")
    for key in REQUIRED:
        value = cfg.get(key)
        if not isinstance(value, str) or not value.strip() or "<" in value:
            raise SetupError(f".workspace.json: '{key}' is not filled in.")
    return cfg


def roots(cfg):
    """Every *_root value as a resolved path, by key. Empty optional keys are left out."""
    return {k: Path(v).expanduser().resolve() for k, v in cfg.items()
            if k.endswith("_root") and isinstance(v, str) and v.strip()}


def inside(child, parent):
    return child == parent or parent in child.parents


def check_roots(cfg):
    """Return a list of problems with where the folders sit."""
    r, bad = roots(cfg), []
    for key, path in r.items():
        if not path.is_dir():
            bad.append(f"{key} does not exist on this machine.")
        if inside(path, ROOT) or inside(ROOT, path):
            bad.append(f"{key} and the repo must not be inside one another.")
    for own in ("private_root", "scratch_root"):
        for client in ("client_docs_root", "client_site_root"):
            if client in r and (inside(r[own], r[client]) or inside(r[client], r[own])):
                bad.append(f"{own} and {client} must not be inside one another.")
    return bad


def blocked_terms(cfg):
    """Return [(line number, term)] from private_root/blocked-terms.txt. Never print the terms."""
    path = roots(cfg)["private_root"] / "blocked-terms.txt"
    if not path.is_file():
        raise SetupError("blocked-terms.txt is missing from private_root.")
    terms = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        term = line.strip()
        if not term or term.startswith("#"):
            continue
        if sum(c.isalnum() for c in term) < 3:
            raise SetupError(f"blocked-terms.txt line {n} is too short to check (3 characters minimum).")
        terms.append((n, term))
    if not terms:
        raise SetupError("blocked-terms.txt has no terms in it.")
    return terms
