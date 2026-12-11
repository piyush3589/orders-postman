"""Starts SubTrack twice (correct build and BUGGY=1 build) and runs every test against both.

- A normal test must PASS on both builds (it guards behaviour that is right in both).
- A test marked @pytest.mark.bug("B2") detects a seeded bug: PASS on the correct build,
  and "xfailed" on the buggy build. If it passes on the buggy build too, it cannot see the
  bug, and strict xfail turns that into a failure.
"""
import os
import socket
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests
from playwright.sync_api import expect

ROOT = Path(__file__).resolve().parent.parent

expect.set_options(timeout=2000)  # fail fast when something is missing from the page


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session", params=["correct", "buggy"])
def server(request, tmp_path_factory):
    port = _free_port()
    db_path = tmp_path_factory.mktemp(f"db_{request.param}") / "subtrack.db"
    env = {**os.environ, "DB_PATH": str(db_path), "TESTING": "1",
           "BUGGY": "1" if request.param == "buggy" else "0"}
    log = (tmp_path_factory.mktemp(f"log_{request.param}") / "server.log").open("w+")
    proc = subprocess.Popen([sys.executable, "-m", "app.server", str(port)], cwd=ROOT, env=env,
                            stdout=log, stderr=subprocess.STDOUT)
    url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 20
    while time.time() < deadline:
        if proc.poll() is not None:
            log.seek(0)
            raise RuntimeError(f"SubTrack ({request.param}) exited early:\n{log.read()[-1500:]}")
        try:
            if requests.get(url + "/health", timeout=1).status_code == 200:
                break
        except requests.RequestException:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError(f"SubTrack ({request.param}) did not start in time")
    yield SimpleNamespace(url=url, db_path=str(db_path), build=request.param)
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture(scope="session")
def base_url(server):
    """Also used by pytest-playwright, so page.goto('/login') works."""
    return server.url


@pytest.fixture(autouse=True)
def clean_state(base_url):
    """Every test starts with no payments and no subscriptions."""
    requests.post(base_url + "/_reset", timeout=5).raise_for_status()


@pytest.fixture
def sql(server):
    """Run a SELECT against the app's database and get the rows back."""
    def run(query, params=()):
        conn = sqlite3.connect(server.db_path)
        try:
            return conn.execute(query, params).fetchall()
        finally:
            conn.close()
    return run


def pytest_collection_modifyitems(items):
    for item in items:
        marker = item.get_closest_marker("bug")
        callspec = getattr(item, "callspec", None)
        if marker and callspec and callspec.params.get("server") == "buggy":
            item.add_marker(pytest.mark.xfail(
                reason=f"seeded bug {marker.args[0]} is present in the BUGGY=1 build",
                strict=True, raises=AssertionError))
