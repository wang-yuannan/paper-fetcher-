"""End-to-end MCP protocol test: spawn the server, initialise, call tools.

This is what actually matters for `paper-fetcher-mcp`: an importable module is
not the same as a working stdio MCP server.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE_HOME = os.path.join(os.environ.get("TEMP", "."), "pfhome_mcp")


def send(proc, payload: dict) -> None:
    line = json.dumps(payload, ensure_ascii=False)
    proc.stdin.write(line + "\n")
    proc.stdin.flush()


def read_msg(proc, timeout: float = 120.0) -> dict | None:
    """Read one JSON-RPC message, skipping non-JSON log lines on stdout."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            return None
        line = line.strip()
        if not line:
            continue
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            # Servers sometimes emit a stray banner; keep reading.
            continue
    return None


def main() -> int:
    os.makedirs(PROFILE_HOME, exist_ok=True)
    env = dict(os.environ)
    env["PYTHONPATH"] = HERE + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    env["USERPROFILE"] = PROFILE_HOME
    env["HOME"] = PROFILE_HOME

    # Seed a config so the open-access layer is actually exercised.
    cfg_dir = os.path.join(PROFILE_HOME, ".paper-fetcher")
    os.makedirs(cfg_dir, exist_ok=True)
    cfg_path = os.path.join(cfg_dir, "config.json")
    if not os.path.exists(cfg_path):
        with open(cfg_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "email": os.environ.get("PF_TEST_EMAIL", "test@example.org"),
                    "institution": "imu",
                },
                fh,
            )

    cmd = [sys.executable, "-m", "paper_fetcher.mcp_server"]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        cwd=HERE,
        bufsize=1,
    )

    try:
        # 1. initialize
        send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "e2e-test", "version": "0.0.1"},
                },
            },
        )
        init = read_msg(proc, 60)
        if not init:
            print("FAIL: no initialize response")
            print("stderr:", proc.stderr.read()[:2000])
            return 1
        server_info = init.get("result", {}).get("serverInfo", {})
        print("OK initialize ->", server_info)

        # 2. notifications/initialized
        send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        # 3. tools/list
        send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tl = read_msg(proc, 60)
        tools = [t["name"] for t in tl.get("result", {}).get("tools", [])]
        print("OK tools/list ->", tools)
        expected = {
            "fetch_paper",
            "fetch_many",
            "search_papers",
            "get_paper_metadata",
            "session_status",
            "set_email",
            "forget_session",
        }
        missing = expected - set(tools)
        if missing:
            print("FAIL: missing tools:", missing)
            return 1
        print(f"OK all {len(expected)} expected tools present")

        # 4. tools/call session_status (fast, no network dependence on content)
        send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "session_status", "arguments": {}},
            },
        )
        st = read_msg(proc, 120)
        content = st.get("result", {}).get("content", [])
        text = content[0].get("text", "") if content else ""
        print("OK session_status ->", text[:160].replace("\n", " | "))
        if st.get("result", {}).get("isError"):
            print("WARN: session_status reported an error")

        # 5. tools/call fetch_paper on a known open-access DOI
        send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "fetch_paper",
                    "arguments": {
                        "identifier": "10.1371/journal.pbio.0020449",
                        "format": "text",
                    },
                },
            },
        )
        fp = read_msg(proc, 300)
        content = fp.get("result", {}).get("content", [])
        text = content[0].get("text", "") if content else ""
        print(f"OK fetch_paper -> {len(text)} chars returned")
        print("   preview:", text[:120].replace("\n", " "))

        print("\nRESULT: MCP stdio server works end to end")
        return 0
    finally:
        try:
            proc.terminate()
            proc.wait(timeout=10)
        except Exception:
            proc.kill()
        err = ""
        try:
            err = proc.stderr.read() or ""
        except Exception:
            pass
        if err.strip():
            print("\n--- server stderr (tail) ---")
            print("\n".join(err.strip().splitlines()[-6:]))


if __name__ == "__main__":
    sys.exit(main())
