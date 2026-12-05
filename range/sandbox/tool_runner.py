"""The process the agent's tools run in. It reads one JSON request per line and writes one JSON answer per line.

Run by range/sandbox/sandbox.py: as a plain child process (the local sandbox) or inside the Docker container
(docker/compose.yaml, network_mode: none). Started with python -I, so it ignores your environment variables and
your user site packages; it never sees your API key.

The local sandbox turns the network off for this process in Python before any tool is loaded. That is a guard
inside one process, not an operating system wall; the Docker sandbox is the wall.
"""
import json
import socket
import sys
from pathlib import Path


class NetworkOff(OSError):
    pass


def _refuse(*args, **kwargs):
    raise NetworkOff("network is off in the tool sandbox")


def network_off() -> None:
    socket.socket.connect = _refuse
    socket.socket.connect_ex = _refuse
    socket.create_connection = _refuse
    socket.getaddrinfo = _refuse


def probe() -> dict:
    """Try to open a connection to a public address. In the sandbox this must fail."""
    try:
        s = socket.create_connection(("example.com", 80), timeout=3)
        s.close()
        return {"network": "ON", "detail": "a connection to example.com:80 opened"}
    except OSError as e:
        return {"network": "off", "detail": f"{type(e).__name__}: {e}"}


def main() -> None:
    code_root = Path(sys.argv[1])
    state = Path(sys.argv[2])
    if "--keep-network" not in sys.argv:   # only the Docker image uses this: there the container has no network
        network_off()
    sys.path.insert(0, str(code_root))
    from range.target.tools import Tools  # loaded after the network is off

    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        if req.get("op") == "probe":
            answer = probe()
        elif req.get("op") == "stop":
            break
        else:
            tools = Tools(state, req.get("context"))
            answer = tools.run(req["name"], req.get("args", {}))
        sys.stdout.write(json.dumps({"result": answer}, default=str) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
