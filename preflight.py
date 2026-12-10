#!/usr/bin/env python3
"""Safe deployment preflight checks for the BIJOY web project.

This checks the Python runtime, required imports, project files, JSON syntax,
and writable project storage. It does not create accounts or start bot tasks.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED_FILES = (
    "app.py",
    "guest_generator.py",
    "br_engine.py",
    "requirements.txt",
    "message_ids.py",
    "BIJOYFF_pb2.py",
    "BIJOYTeam_pb2.py",
    "StartMatch_pb2.py",
    "thunderFF_pb2.py",
    "reqClan_pb2.py",
    "infoClan_pb2.py",
)
REQUIRED_MODULES = (
    "aiohttp",
    "httpx",
    "Crypto.Cipher.AES",
    "protobuf_decoder.protobuf_decoder",
)
JSON_FILES = (
    "accounts.json",
    "token_cache.json",
    "devices.json",
    "glory.json",
    "clan_history.json",
    "users.json",
    "coupons.json",
    "notices.json",
    "clan_state.json",
)


def fail(message: str) -> None:
    print(f"[FAIL] {message}")


def main() -> int:
    errors = 0
    print("BIJOY deployment preflight")
    print(f"Python: {sys.version.split()[0]}")
    if sys.version_info < (3, 9):
        fail("Python 3.9 or newer is required.")
        errors += 1

    for name in REQUIRED_FILES:
        if not (ROOT / name).is_file():
            fail(f"Missing required project file: {name}")
            errors += 1

    for module in REQUIRED_MODULES:
        try:
            importlib.import_module(module)
            print(f"[OK] Dependency import: {module}")
        except Exception as exc:
            fail(f"Cannot import {module}: {type(exc).__name__}: {exc}")
            errors += 1

    for name in JSON_FILES:
        path = ROOT / name
        if not path.exists():
            continue
        try:
            with path.open("r", encoding="utf-8") as handle:
                json.load(handle)
            print(f"[OK] JSON syntax: {name}")
        except Exception as exc:
            fail(f"Invalid JSON in {name}: {type(exc).__name__}: {exc}")
            errors += 1

    try:
        port = int(os.environ.get("PORT", "20000"))
        if not 1 <= port <= 65535:
            raise ValueError("outside valid TCP port range")
        print(f"[OK] PORT configuration: {port}")
    except Exception as exc:
        fail(f"Invalid PORT environment setting: {exc}")
        errors += 1

    try:
        probe = ROOT / ".preflight_write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        print("[OK] Project directory is writable")
    except Exception as exc:
        fail(f"Project directory is not writable: {type(exc).__name__}: {exc}")
        errors += 1

    if errors:
        print(f"Preflight failed: {errors} issue(s). Fix these before starting the web app.")
        return 1
    print("Preflight passed. Starting the existing application now is safe to attempt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
