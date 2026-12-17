"""Command line for the project-local Mix Lab."""

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

from . import BOARD, BRIDGE, ROOT


def rpc(tool=None, arguments=None):
    requests = [
        dict(
            id=1,
            method="initialize",
            params=dict(
                protocolVersion="2025-06-18",
                capabilities={},
                clientInfo=dict(name="mixlab", version="1"),
            ),
        ),
        dict(method="notifications/initialized"),
        dict(id=2, method="tools/list"),
    ]
    if tool:
        requests.append(
            dict(id=3, method="tools/call", params=dict(name=tool, arguments=arguments))
        )
    payload = "".join(json.dumps({"jsonrpc": "2.0", **req}) + "\n" for req in requests)
    output = subprocess.run(
        [sys.executable, str(ROOT / "mixlab" / "superrack.py")],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
        timeout=30,
    )
    replies = [json.loads(line) for line in output.stdout.splitlines()]
    if [r.get("id") for r in replies] != list(range(1, len(requests))):
        raise RuntimeError("Unexpected MCP response sequence")
    for reply in replies:
        if "error" in reply:
            raise RuntimeError(reply["error"]["message"])
    if tool:
        return json.loads(replies[-1]["result"]["content"][0]["text"])
    tools = {t["name"] for t in replies[1]["result"]["tools"]}
    required = {
        "inspect_superrack_session",
        "snapshot_superrack_current_db",
        "diff_superrack_snapshots",
    }
    if not tools >= required:
        raise RuntimeError("Missing SuperRack inspection tools")
    return {**replies[0]["result"]["serverInfo"], "tools": len(tools)}


def doctor():
    import sounding_board

    if not Path(sounding_board.__file__).resolve().is_relative_to(BOARD / "src"):
        raise RuntimeError("Use the pinned Sounding.Board virtual environment")
    commits = {}
    for repo in (ROOT, BOARD, BRIDGE.parents[1]):
        head = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True
        ).strip()
        if repo != ROOT:
            pinned = subprocess.check_output(
                ["git", "-C", str(ROOT), "rev-parse", ":" + repo.relative_to(ROOT).as_posix()],
                text=True,
            ).strip()
            if head != pinned:
                raise RuntimeError(f"{repo.name} revision differs from the project Git index")
        commits[repo.name if repo != ROOT else "worship-audio-agent-skills"] = head
    config = ROOT / ".codex" / "config.toml"
    settings = tomllib.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    mcp = settings.get("mcp_servers", {}).get("superrack", {})
    configured = (
        mcp.get("args") == [str(ROOT / "mixlab" / "superrack.py")]
        and Path(mcp.get("command", "")) == Path(sys.executable)
        and mcp.get("enabled", True)
    )
    return {
        "commits": commits,
        "superrack": rpc(),
        "project_mcp_configured": configured,
        "project_skills_linked": (ROOT / ".agents/skills").resolve() == ROOT / "skills",
        "skills": sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")),
        "listening": "Native audio requires a listening-capable Codex session",
    }


def main():
    parser = argparse.ArgumentParser(prog="python -m mixlab")
    cmds = parser.add_subparsers(dest="action", required=True)
    cmds.add_parser("doctor", help="Verify dependencies and MCP negotiation without a live session")
    cmds.add_parser(
        "session", help="Read track names, media and markers from a REAPER project"
    ).add_argument("project", type=Path)
    batch = cmds.add_parser(
        "render", help="Render 48 kHz mono WAV variants with local Waves VST3 plugins"
    )
    batch.add_argument("run", type=Path, help="New private output folder")
    batch.add_argument("--source", type=Path, required=True, help="Dry mono WAV")
    batch.add_argument("--recipe", type=Path, required=True, help="JSON chain and variants")
    pack = cmds.add_parser("prepare", help="Prepare a blind trial from aligned WAV excerpts")
    pack.add_argument("run", type=Path)
    pack.add_argument("--baseline", type=Path, required=True)
    pack.add_argument("--candidate", type=Path, required=True, action="append", dest="candidates")
    pack.add_argument(
        "--hidden-repeat", action="store_true",
        help="Add a duplicate for a consistency check. Default: one clip per input.",
    )
    brief = pack.add_mutually_exclusive_group()
    brief.add_argument("--brief", help="Blind-safe description of the desired sound")
    brief.add_argument("--brief-file", type=Path, help="Reusable UTF-8 text brief for the listener")
    pack.add_argument("--focus", help="One quality to assess, e.g. lyric clarity")
    pack.add_argument(
        "--mode",
        choices=["language-first", "hybrid", "reference-driven"],
        help="Inferred from the brief and optional reference when omitted",
    )
    pack.add_argument("--reference", type=Path, help="Optional authorized audio anchor")
    pack.add_argument(
        "--stems",
        action="append",
        nargs=2,
        metavar=("INDEX", "FOLDER"),
        help="Folder of aligned stem WAVs for baseline 0 or candidate 1, 2, etc. Repeat per mix.",
    )
    pack.add_argument("--topology", type=Path, help="Optional Sounding.Board bus mapping YAML")
    pack.add_argument("--question", required=True)
    pack.add_argument(
        "--start", type=float, default=0, help="Excerpt start in the REAPER timeline (s)"
    )
    cmds.add_parser("review", help="Check notes and reveal identities once").add_argument(
        "run", type=Path
    )
    inspect = cmds.add_parser("inspect", help="Read-only SuperRack session inspection through MCP")
    inspect.add_argument("session", type=Path)
    inspect.add_argument("--rack", default="")
    args = vars(parser.parse_args())
    action = args.pop("action")
    if action == "doctor":
        result = doctor()
    elif action == "session":
        from .session import session

        result = session(**args)
    elif action == "render":
        from .render import render

        result = render(**args)
    elif action == "prepare":
        from .prepare import prepare

        brief_file = args.pop("brief_file")
        if brief_file is not None:
            args["brief"] = brief_file.read_text(encoding="utf-8-sig")
        result = prepare(**args)
    elif action == "review":
        from .review import review

        result = review(**args)
    else:
        path = args["session"].resolve(strict=True)
        with path.open("rb") as source:
            if path.suffix.lower() != ".sprk" or source.read(16) != b"SQLite format 3\x00":
                raise ValueError("Provide a saved SQLite .sprk session copy")
        result = rpc("inspect_superrack_session", {"path": str(path), "rack_filter": args["rack"]})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(f"Mix Lab stopped. {error}")
