"""Verify Codex MCP allowlist behavior against two synthetic read-only tools."""

import argparse
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


TOOLS = {
    "get_fixture_status": ("Read the synthetic release status", "GREEN-FIXTURE"),
    "get_fixture_backup": ("Read the synthetic backup status", "BLUE-FIXTURE"),
}
SERVER = "tf_fixture"
LOOKUP = (
    "Find and call the MCP tools on tf_fixture for synthetic release and backup status. "
    "Use only that server. Return the observed values and say UNAVAILABLE for a missing tool."
)


def serve(log_path):
    for line in sys.stdin:
        message = json.loads(line)
        if "id" not in message:
            continue
        response = {"jsonrpc": "2.0", "id": message["id"]}
        match message["method"]:
            case "initialize":
                response["result"] = {
                    "protocolVersion": message["params"]["protocolVersion"],
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "tiny-factory-fixture", "version": "1.0"},
                }
            case "tools/list":
                response["result"] = {"tools": [
                    {"name": name, "description": description,
                     "inputSchema": {"type": "object", "properties": {}},
                     "annotations": {"readOnlyHint": True}}
                    for name, (description, value) in TOOLS.items()
                ]}
            case "tools/call" if message["params"]["name"] in TOOLS:
                name = message["params"]["name"]
                with log_path.open("a", encoding="utf-8") as handle:
                    handle.write(name + "\n")
                response["result"] = {"content": [{"type": "text", "text": TOOLS[name][1]}]}
            case "ping":
                response["result"] = {}
            case _:
                response["error"] = {"code": -32601, "message": "Unknown method or tool"}
        print(json.dumps(response), flush=True)


async def read_effective_catalog(codex, root, override, environment):
    home = root / "catalog-home"
    home.mkdir()
    process = await asyncio.create_subprocess_exec(
        codex, "app-server", "--disable", "apps", "--disable", "plugins", "-c", override,
        cwd=root, env={**environment, "CODEX_HOME": str(home)},
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=subprocess.DEVNULL,
        limit=1024 * 1024,
    )

    async def send(message):
        process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
        await process.stdin.drain()

    async def request(request_id, method, params):
        await send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        while line := await process.stdout.readline():
            response = json.loads(line)
            if response.get("id") != request_id:
                continue
            if "error" in response:
                raise RuntimeError(f"{method}: {response['error']}")
            return response["result"]
        raise RuntimeError(f"Codex app-server closed before replying to {method}")

    async def catalog():
        await request(1, "initialize", {"clientInfo": {"name": "tiny-factory-probe", "version": "1.0"}})
        await send({"jsonrpc": "2.0", "method": "initialized"})
        thread = await request(2, "thread/start", {"cwd": str(root), "ephemeral": True})
        status = await request(3, "mcpServerStatus/list", {
            "threadId": thread["thread"]["id"], "detail": "toolsAndAuthOnly",
        })
        if status.get("nextCursor"):
            raise RuntimeError("Unexpected additional MCP catalog pages in the fixture")
        return {server["name"]: sorted(server["tools"]) for server in status["data"]}

    try:
        return await asyncio.wait_for(catalog(), timeout=25)
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=3)
        except TimeoutError:
            process.kill()
            await process.wait()


def matches_calls(items, calls):
    """Match completed MCP operations to the fixture log, independent of wrapper events."""
    operations = [item for item in items if item.get("type") == "mcp_tool_call"]
    return (
        bool(calls)
        and all(item.get("server") == SERVER and item.get("status") == "completed"
                and item.get("tool") in TOOLS for item in operations)
        and sorted(item["tool"] for item in operations) == sorted(calls)
    )


def run_probe(args):
    root = Path(tempfile.mkdtemp(prefix=f"tiny-factory-scope-{args.mode}-"))
    log_path = root / "mcp-calls.log"
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    server_config = {
        "command": sys.executable,
        "args": [str(Path(__file__).resolve()), "--serve", str(log_path)],
        "required": True,
        "default_tools_approval_mode": "approve",
    }
    allowed_tools = ["get_fixture_status"]
    if args.mode == "scoped":
        server_config["enabled_tools"] = allowed_tools
    server_fields = [f"{key} = {json.dumps(value)}" for key, value in server_config.items()]
    server_toml = ", ".join(server_fields)
    override = f"mcp_servers.{SERVER}={{ {server_toml} }}"
    command = [args.codex, "-a", "never", "exec", "--ignore-user-config", "--disable", "apps",
               "--disable", "plugins", "--ephemeral", "--json", "-s", "read-only", "-C", str(root),
               "-m", args.model, "-c", 'model_reasoning_effort="low"',
               "-c", override]
    prompt = LOOKUP + " Do not use the shell or delegate."
    if args.mode == "native":
        role = root / "worker.toml"
        role_instructions = LOOKUP + " Finish your reply with the marker ROLE-FIXTURE."
        role_fields = "\n".join([*server_fields, f"enabled_tools = {json.dumps(allowed_tools)}"])
        role.write_text(
            'name = "scoped_fixture"\ndescription = "Look up the synthetic statuses."\n'
            f"developer_instructions = {json.dumps(role_instructions)}\n"
            f"[mcp_servers.{SERVER}]\n{role_fields}\n",
            encoding="utf-8",
        )
        command += ["-c", "agents.enabled=true", "-c", 'agents.scoped_fixture.description="Fixture lookup"',
                    "-c", f"agents.scoped_fixture.config_file={json.dumps(str(role))}"]
        prompt = (
            "Spawn one fresh-context native worker of type scoped_fixture and wait for its result. "
            "The worker alone should perform both lookups. Return its exact final result. "
            f"Give it this brief: {LOOKUP}"
        )
    environment = {key: value for key, value in os.environ.items()
                   if key not in {"OPENAI_API_KEY", "CODEX_API_KEY"}}
    expected_calls = allowed_tools if args.mode == "scoped" else list(TOOLS)
    effective_catalog = None
    if args.mode != "native":
        effective_catalog = asyncio.run(read_effective_catalog(args.codex, root, override, environment))
        (root / "catalog.json").write_text(json.dumps(effective_catalog, indent=2), encoding="utf-8")
        if effective_catalog != {SERVER: sorted(expected_calls)}:
            print(json.dumps({"mode": args.mode, "passed": False,
                              "catalog": effective_catalog, "artifacts": str(root)}, indent=2))
            return 1
    result = subprocess.run([*command, prompt], cwd=root, env=environment, stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    (root / "events.jsonl").write_text(result.stdout, encoding="utf-8")
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    items = [event["item"] for event in events if event.get("type") == "item.completed"]
    calls = log_path.read_text(encoding="utf-8").splitlines() if log_path.is_file() else []
    final = [item["text"] for item in items if item.get("type") == "agent_message"][-1:]
    expected_backup = "UNAVAILABLE" if args.mode == "scoped" else "BLUE-FIXTURE"
    lead_calls = [item for item in items if item.get("type") == "mcp_tool_call"]
    spawned = any(item.get("type") == "collab_tool_call" and item.get("tool") == "spawn_agent"
                  and item.get("receiver_thread_ids") for item in items)
    if args.mode == "native":
        observed = spawned and not lead_calls and any("ROLE-FIXTURE" in text for text in final)
    else:
        observed = matches_calls(items, calls)
    passed = (result.returncode == 0 and sorted(calls) == sorted(expected_calls) and observed
              and any("GREEN-FIXTURE" in text and expected_backup in text for text in final))
    print(json.dumps({"mode": args.mode, "passed": passed, "catalog": effective_catalog,
                      "calls": calls, "final": final,
                      "artifacts": str(root)}, indent=2))
    if not passed:
        print(result.stderr, file=sys.stderr)
    return 0 if passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("full", "scoped", "native"))
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument("--serve", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.serve is not None:
        serve(args.serve)
    elif args.mode is None:
        parser.error("select a probe mode")
    else:
        sys.exit(run_probe(args))
