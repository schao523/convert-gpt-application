"""Build the reviewed Codex plugin from immutable imported bytes."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile


PLUGIN_ID = 'gpt-0564fa930f0f456ee4f9de0156eb9f07'
VERSION = '1.0.0'
EXPECTED_MEMBERS = [{'path': '.codex-plugin/plugin.json', 'size': 1479, 'sha256': '7ad438940633a43dc9ebb9565756d39a7db5e5faa38b35c6ff49a14c9cd12caf'}, {'path': 'assets/gpt-icon.png', 'size': 365054, 'sha256': 'b6e95e4f629e4662bf7ab5889e737ac64f060273ddda40b315e1b5669c5731dd'}, {'path': 'plugin.json', 'size': 1645, 'sha256': '2adf54a852f85370df549592bdab1c5ac3de9749dc867bfeecbebb67a8eabe67'}, {'path': 'skills/instructions/SKILL.md', 'size': 14516, 'sha256': '4e2daaafad1c55033184c5f982f6ea84f8c358675d2c04b5b818e4388ca21d6d'}, {'path': 'skills/instructions/agents/openai.yaml', 'size': 321, 'sha256': '1017e2bb0637989a52ebc6cc5d9cca44b6b827df5bce6c4727127c5636cf1a76'}, {'path': 'skills/instructions/lookup/knowledge-index.json', 'size': 995, 'sha256': '041de5ad8090a7b381e9f1c4274ba65a34910544fb529d5516f33b13204ae516'}, {'path': 'skills/instructions/references/AI 工具套餐體系.pdf', 'size': 4173693, 'sha256': '0af0e096925e1dc72f2e4bb44b44acc65512579e0c557295c9d9d83fb656745a'}, {'path': 'skills/instructions/references/AI 工具套餐體系總覽清單.pdf', 'size': 4117177, 'sha256': 'df22693b74311346ef6e99c96c1a2143105c32dcfd83a6dd189f089606e075a8'}, {'path': 'skills/instructions/references/Optimization Strategy Library.md', 'size': 4003, 'sha256': 'cb5795830f142a241df8499f3fe0269e8458a0b19d2fb79726309dc0dc8e7da7'}, {'path': 'skills/instructions/references/delimiter_rules.md', 'size': 2873, 'sha256': '1b2cdd524660e33f8bcd22f7d3016b0e8a9fc63df00f7b54a40d750187bce08d'}, {'path': 'skills/instructions/references/dynamic_prompt_optimizer.md', 'size': 4416, 'sha256': '38d7c74d7e59eb0f7230b4c47a59ae202511ea79ec2b3ac681591a75e8897cda'}, {'path': 'skills/instructions/references/prompt_design_rules.md', 'size': 3125, 'sha256': 'f1ee04647c4b3eef547dbb990ca71ea0280bf1714242203b0ce7e664a8bd1b7e'}, {'path': 'skills/instructions/references/suite_tool_mapping.md', 'size': 2674, 'sha256': 'bf840611c41c817b25706b41e98770f78f6da2a830c86ccba7d4517b29e16245'}, {'path': 'skills/instructions/references/suite_type_mapping.md', 'size': 2285, 'sha256': '2560222f6d389079c4097a046f6d3516a403bd5e329929180b05c6714149801d'}, {'path': 'skills/instructions/references/template_library.md', 'size': 3939, 'sha256': '24763c7b983469974a7b13e230964f904b3ee7d06e318290235a260171d907b3'}]
EXPECTED_TREE_SHA256 = '9c6952ed91f7d93b85b73ef657db7711b04c9969e62a76386dd494da866625c7'


def _tree_manifest(root: Path) -> list[dict[str, object]]:
    members = []
    for directory, names, files in os.walk(root, topdown=True, followlinks=False):
        directory_path = Path(directory)
        for name in sorted(names):
            child = directory_path / name
            attributes = getattr(child.lstat(), "st_file_attributes", 0)
            if child.is_symlink() or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                raise ValueError("imported_plugin_tree_mismatch")
        for name in sorted(files):
            child = directory_path / name
            attributes = getattr(child.lstat(), "st_file_attributes", 0)
            if child.is_symlink() or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                raise ValueError("imported_plugin_tree_mismatch")
            content = child.read_bytes()
            members.append({
                "path": child.relative_to(root).as_posix(),
                "size": len(content),
                "sha256": sha256(content).hexdigest(),
            })
    return sorted(members, key=lambda item: item["path"])


def _tree_identity(root: Path) -> None:
    members = _tree_manifest(root)
    encoded = json.dumps(
        members, ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode("ascii")
    if members != EXPECTED_MEMBERS or sha256(encoded).hexdigest() != EXPECTED_TREE_SHA256:
        raise ValueError("imported_plugin_tree_mismatch")


def _identity(root: Path) -> tuple[str, str]:
    identities = []
    for relative in ("plugin.json", ".codex-plugin/plugin.json"):
        payload = json.loads((root / relative).read_text(encoding="utf-8"))
        author = payload.get("author")
        if isinstance(author, dict):
            author = author.get("name")
        identities.append((payload.get("name"), payload.get("version"), author))
    if identities[0] != identities[1] or identities[0][:2] != (PLUGIN_ID, VERSION):
        raise ValueError("imported_plugin_identity_mismatch")
    return PLUGIN_ID, VERSION


def build(source: Path, destination: Path) -> Path:
    source = source.resolve()
    imported = source / "imported-plugin"
    license_path = source / "LICENSE"
    if not license_path.is_file():
        raise ValueError("license_missing")
    _identity(imported)
    _tree_identity(imported)
    target = destination.resolve() / "plugins" / PLUGIN_ID
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_root = Path(tempfile.mkdtemp(prefix=f".{PLUGIN_ID}-", dir=target.parent))
    staged = temporary_root / PLUGIN_ID
    try:
        shutil.copytree(imported, staged, copy_function=shutil.copy2)
        _identity(staged)
        _tree_identity(staged)
        for relative, digest in {'LICENSE': 'a3eb722b1a1a8957695f5df2b17d9c3be3f6163d97d0980c0c4c6e955a57653f', 'THIRD_PARTY_NOTICES.md': '83fbf9d144baef7c7edf92123290a4738ee8e9a829ba805adaf5f008ac8324d8'}.items():
            overlay = source / relative
            if (staged / relative).exists():
                raise ValueError("release_overlay_collision:" + relative)
            if overlay.is_symlink() or not overlay.is_file():
                raise ValueError("release_overlay_missing:" + relative)
            data = overlay.read_bytes()
            if sha256(data).hexdigest() != digest:
                raise ValueError("release_overlay_digest_mismatch:" + relative)
            (staged / relative).write_bytes(data)
        if target.exists():
            shutil.rmtree(target)
        os.replace(staged, target)
    finally:
        if temporary_root.exists():
            shutil.rmtree(temporary_root)
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if args.version != VERSION:
        raise ValueError("version_mismatch")
    build(args.source, args.destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
