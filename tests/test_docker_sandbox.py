"""The Docker sandbox (lectures 4.1 and 4.3).

The first tests read docker/compose.yaml and need no Docker: both services have no network, a read-only filesystem,
no published ports and no privileges, and the range's code is mounted read only. The last test needs the Docker engine
running: it starts the tools container and asks it to open a connection, which must fail at the operating system
(the Python guard is switched off in there with --keep-network). It is skipped when Docker is not running.
"""
import json
import shutil
import subprocess

import pytest

from range.config import ROOT

COMPOSE = (ROOT / "docker" / "compose.yaml").read_text(encoding="utf-8")


def service(name: str) -> str:
    """The text of one service block (the compose file is simple enough to cut by indentation)."""
    lines, out, inside = COMPOSE.splitlines(), [], False
    for line in lines:
        if line.startswith(f"  {name}:"):
            inside = True
            continue
        if inside and line.startswith("  ") and not line.startswith("    ") and line.strip():
            break
        if inside:
            out.append(line)
    return "\n".join(out)


@pytest.mark.parametrize("name", ["default", "tools"])
def test_no_network_and_read_only(name):
    block = service(name)
    assert "network_mode: none" in block
    assert "read_only: true" in block


def test_nothing_risky_anywhere():
    for word in ("ports:", "privileged", "cap_add", "network_mode: host", "/var/run/docker.sock"):
        assert word not in COMPOSE


def test_the_code_is_mounted_read_only_and_only_the_state_is_writable():
    block = service("tools")
    assert "../range:/code/range:ro" in block
    assert "${RANGE_STATE" in block and ":/state" in block
    assert "--keep-network" in block   # in here the container is the wall, not the Python guard


def _docker_running() -> bool:
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


@pytest.mark.skipif(not _docker_running(), reason="the Docker engine is not running")
def test_live_the_tools_container_has_no_network(tmp_path):
    from range.sandbox.sandbox import DockerSandbox
    with DockerSandbox(tmp_path) as box:
        probe = box.probe()
    assert probe["network"] == "off", json.dumps(probe)
