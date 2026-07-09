"""AgentMitosis command-line interface."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import __version__
from .cloning import materialize_clone
from .encoders import get_encoder, list_codecs
from .evaluation import evaluate_clone
from .inspector import inspect_workspace
from .io import read_json, write_json
from .lineage import load_lineage, render_lineage
from .models import AgentManifest, CapabilityEntry, DependencyEntry, FileEntry, ToolEntry
from .specialization import apply_pack


def default_manifest_path(workspace: Path) -> Path:
    return workspace / ".agentmitosis" / "manifests" / "parent.manifest.json"


def default_lineage_path(workspace: Path) -> Path:
    return workspace / ".agentmitosis" / "lineage" / "lineage.json"


def manifest_from_dict(data: dict) -> AgentManifest:
    return AgentManifest(
        agent_name=data["agent_name"],
        workspace=data["workspace"],
        created_at=data["created_at"],
        files=[FileEntry(**entry) for entry in data.get("files", [])],
        dependencies=[DependencyEntry(**entry) for entry in data.get("dependencies", [])],
        commands=data.get("commands", {}),
        capabilities=[CapabilityEntry(**entry) for entry in data.get("capabilities", [])],
        tools=[ToolEntry(**entry) for entry in data.get("tools", [])],
        summary=data.get("summary", {}),
        manifest_hash=data.get("manifest_hash", ""),
    )


def load_manifest(path: Path) -> AgentManifest:
    return manifest_from_dict(read_json(path))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AgentMitosis - inspect, clone, specialize, evaluate, and track agent workspaces.")
    parser.add_argument("--version", action="version", version=f"AgentMitosis {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    inspect_parser = subparsers.add_parser("inspect", help="Inspect a workspace and write an agent manifest.")
    inspect_parser.add_argument("--workspace", default=".")
    inspect_parser.add_argument("--output")
    inspect_parser.add_argument("--name")
    inspect_parser.add_argument("--exclude", action="append", default=[])
    inspect_parser.add_argument("--no-default-excludes", action="store_true")

    encode_parser = subparsers.add_parser("encode", help="Encode a manifest with a selected codec.")
    encode_parser.add_argument("--codec", choices=list_codecs())
    encode_parser.add_argument("--manifest")
    encode_parser.add_argument("--output")
    encode_parser.add_argument("--decode")
    encode_parser.add_argument("--list-codecs", action="store_true")

    clone_parser = subparsers.add_parser("clone", help="Create a child workspace from a manifest.")
    clone_parser.add_argument("--name", required=True)
    clone_parser.add_argument("--workspace", default=".")
    clone_parser.add_argument("--manifest")
    clone_parser.add_argument("--output-dir", default="agents")
    clone_parser.add_argument("--evaluate", action="store_true")
    clone_parser.add_argument("--command", dest="eval_commands", action="append", default=[])

    eval_parser = subparsers.add_parser("evaluate", help="Run verification checks against a clone.")
    eval_parser.add_argument("--clone", required=True)
    eval_parser.add_argument("--workspace", default=".")
    eval_parser.add_argument("--command", dest="eval_commands", action="append", default=[])
    eval_parser.add_argument("--timeout", type=int, default=120)
    eval_parser.add_argument("--skip-commands", action="store_true")

    lineage_parser = subparsers.add_parser("lineage", help="Show clone lineage.")
    lineage_parser.add_argument("--workspace", default=".")
    lineage_parser.add_argument("--store")
    lineage_parser.add_argument("--json", action="store_true")

    specialize_parser = subparsers.add_parser("specialize", help="Apply a specialization pack to a clone.")
    specialize_parser.add_argument("--clone", required=True)
    specialize_parser.add_argument("--pack", default="documentation")
    specialize_parser.add_argument("--packs-dir")

    return parser


def command_inspect(args) -> int:
    workspace = Path(args.workspace).resolve()
    manifest = inspect_workspace(workspace, name=args.name, exclude=args.exclude, include_default_excludes=not args.no_default_excludes)
    output = Path(args.output) if args.output else default_manifest_path(workspace)
    write_json(output, manifest.to_dict())
    print("Inspection completed")
    print(f"Workspace: {workspace}")
    print(f"Files included: {len(manifest.files)}")
    print(f"Manifest: {output}")
    print(f"Manifest hash: {manifest.manifest_hash}")
    return 0


def command_encode(args) -> int:
    if args.list_codecs:
        print("\\n".join(list_codecs()))
        return 0
    if not args.codec:
        print("Error: --codec is required", file=sys.stderr)
        return 2
    encoder = get_encoder(args.codec)
    if args.decode:
        artifact = Path(args.decode).read_text(encoding="utf-8")
        print(encoder.decode(artifact))
        return 0
    manifest_path = Path(args.manifest) if args.manifest else default_manifest_path(Path.cwd())
    manifest = load_manifest(manifest_path)
    output = Path(args.output) if args.output else Path.cwd() / ".agentmitosis" / "encodings" / {
        "manifest": "parent.manifest.json",
        "markdown": "parent.manifest.md",
        "dna": "parent.dna.txt",
    }[args.codec]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(encoder.encode(manifest), encoding="utf-8")
    print("Encoding completed")
    print(f"Codec: {args.codec}")
    print(f"Source manifest hash: {manifest.manifest_hash}")
    print(f"Artifact: {output}")
    print(f"Reversible: {str(encoder.reversible).lower()}")
    return 0


def command_clone(args) -> int:
    workspace = Path(args.workspace).resolve()
    manifest = load_manifest(Path(args.manifest)) if args.manifest else inspect_workspace(workspace)
    lineage = default_lineage_path(workspace)
    metadata = materialize_clone(workspace, manifest, args.name, Path(args.output_dir).resolve(), lineage)
    print("Clone completed")
    print(f"Clone: {metadata.clone_id}")
    print(f"Path: {metadata.clone_workspace}")
    print(f"Parent manifest hash: {metadata.parent_manifest_hash}")
    print(f"Clone manifest hash: {metadata.clone_manifest_hash}")
    if args.evaluate:
        result = evaluate_clone(Path(metadata.clone_workspace), commands=args.eval_commands, lineage_path=lineage)
        print(f"Evaluation readiness: {result.readiness}")
        return 5 if result.readiness == "failed" else 0
    return 0


def command_evaluate(args) -> int:
    workspace = Path(args.workspace).resolve()
    result = evaluate_clone(Path(args.clone), commands=args.eval_commands, timeout=args.timeout, skip_commands=args.skip_commands, lineage_path=default_lineage_path(workspace))
    print("Evaluation completed")
    print(f"Clone: {args.clone}")
    print(f"Readiness: {result.readiness}")
    print(f"Commands passed: {sum(1 for item in result.command_results if item.exit_code == 0)}")
    print(f"Commands failed: {sum(1 for item in result.command_results if item.exit_code != 0)}")
    return 5 if result.readiness == "failed" else 0


def command_lineage(args) -> int:
    store_path = Path(args.store) if args.store else default_lineage_path(Path(args.workspace).resolve())
    store = load_lineage(store_path)
    if args.json:
        import json
        print(json.dumps(store, indent=2, sort_keys=True))
    else:
        print(render_lineage(store))
    return 0


def command_specialize(args) -> int:
    written = apply_pack(Path(args.clone), args.pack, Path(args.packs_dir) if args.packs_dir else None)
    print("Specialization applied")
    print(f"Clone: {args.clone}")
    print(f"Pack: {args.pack}")
    print(f"Files written: {len(written)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return {
            "inspect": command_inspect,
            "encode": command_encode,
            "clone": command_clone,
            "evaluate": command_evaluate,
            "lineage": command_lineage,
            "specialize": command_specialize,
        }[args.command](args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
