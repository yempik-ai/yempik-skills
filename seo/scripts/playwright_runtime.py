"""Run Playwright's driver and browser installer with a verified host Node.js."""

import os
import re
import runpy
import shutil
import subprocess

from playwright.sync_api import sync_playwright as _sync_playwright


def configure_node() -> None:
    node = shutil.which(os.environ.get("PLAYWRIGHT_NODEJS_PATH") or "node")
    if not node:
        raise RuntimeError("Install Node.js or set PLAYWRIGHT_NODEJS_PATH to a Node.js executable.")

    version = subprocess.check_output([node, "--version"], text=True, timeout=5).strip()
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version)
    if not match:
        raise RuntimeError(f"Unrecognized Node.js version: {version}")
    major, minor, patch = map(int, match.groups())
    if major == 26 and (minor, patch) < (15, 1):
        raise RuntimeError(f"Node.js {version} is affected by CVE-2026-143945. Upgrade to 26.15.1 or later.")
    os.environ["PLAYWRIGHT_NODEJS_PATH"] = os.path.abspath(node)


def sync_playwright():
    configure_node()
    return _sync_playwright()


if __name__ == "__main__":
    configure_node()
    runpy.run_module("playwright", run_name="__main__")
