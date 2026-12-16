"""Translate the pinned SuperRack bridge to newline-delimited MCP stdio."""

import json
import sqlite3
import sys
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

if not __package__:  # Codex launches this file directly, including from other directories.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mixlab import BRIDGE  # noqa: E402


def load_bridge(path):
    """Load only the submodule file, even if another server is on PYTHONPATH."""
    if not path.is_file():
        raise SystemExit(
            "Missing SuperRack bridge. Run git submodule update --init external/waves-superrack-mcp"
        )
    spec = spec_from_file_location("_mixlab_superrack_bridge", path)
    module = module_from_spec(spec)
    # Dataclasses in the bridge look up their defining module during import.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


bridge = load_bridge(BRIDGE)


def connect_readonly(path):
    # Encode '#' and '?' so SQLite treats them as path characters. In particular,
    # the Windows Codex temporary directory itself can contain a '#'.
    if not path.is_file():
        raise bridge.ToolError(f"Database does not exist: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def inspect_session(args):
    # Upstream 0.47.0 eagerly looks for a live Current*.dat even with an explicit
    # saved session. Use its read-only inspector directly for offline .sprk files.
    path = Path(args.get("path") or "").expanduser()
    if path.suffix.lower() != ".sprk":
        return bridge.inspect_session_tool(args)
    return bridge.inspect_database(
        path,
        rack_filter=args.get("rack_filter"),
        plugin_filter=args.get("plugin_filter"),
        max_plugins=int(args.get("max_plugins", 300)),
    )


def main():
    # Use the upstream dispatcher and all of its confirmation checks unchanged.
    # Its standalone writer uses Content-Length framing, which Codex cannot read.
    name = "inspect_superrack_session"
    bridge.connect_readonly = connect_readonly
    bridge.TOOLS[name] = replace(bridge.TOOLS[name], handler=inspect_session)
    for line in sys.stdin.buffer:
        try:
            message = json.loads(line)
            if not isinstance(message, dict) or not isinstance(message.get("method"), str):
                reply = bridge.make_response(
                    None, error={"code": -32600, "message": "Invalid request"}
                )
            else:
                reply = bridge.handle_request(message)
        except (UnicodeError, json.JSONDecodeError):
            reply = bridge.make_response(None, error={"code": -32700, "message": "Parse error"})
        if reply is not None:
            print(json.dumps(reply, default=bridge.json_default, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
