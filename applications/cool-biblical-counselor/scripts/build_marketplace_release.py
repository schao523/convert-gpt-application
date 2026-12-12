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


PLUGIN_ID = 'cool-biblical-counselor'
VERSION = '0.1.2'
EXPECTED_MEMBERS = [{'path': '.codex-plugin/plugin.json', 'size': 1025, 'sha256': 'b96773eab7dc50404fbd9588b1b1e2fec5f303418c52043eb04ca6df0b22dac0'}, {'path': 'PLUGIN-BUILDER-MANIFEST.json', 'size': 53674, 'sha256': '0f9beaca47751fe64fb570929bd061c75418ee3ecb141cc704243360eb3757c4'}, {'path': 'README.md', 'size': 965, 'sha256': 'eb265e1c19034283ead7192096d4efbf62e25bb75802bd641ae4ef2b54937597'}, {'path': 'THIRD_PARTY_NOTICES.md', 'size': 568, 'sha256': 'ac89b92b4d41586f1e6acb809e88a2a6ea79c8f36c33df12020f8d14fce49ab7'}, {'path': 'assets/cbc.png', 'size': 423, 'sha256': '034bcf9e689f6e221074e98dcc17f88bdb2a6d1ce3d1a584b551bdc788f306a6'}, {'path': 'plugin.json', 'size': 1222, 'sha256': '0e779aacdb43718059cbe0cb4284e8968b4ca8bb7757a1a7ed0eb8f3d5de1e80'}, {'path': 'skills/inductive-study/SKILL.md', 'size': 1237, 'sha256': '2b4a63d6952f76aad8ed22009317bf2d2df92c944a86adc2ae92579b2c8781b1'}, {'path': 'skills/inductive-study/agents/openai.yaml', 'size': 144, 'sha256': '451b31b8489cd23649bc50de83d16aaed3a3d34ff6fb06b0be17867f369e4338'}, {'path': 'skills/pastoral-counseling/SKILL.md', 'size': 1958, 'sha256': '3fcdfd53176590d00f7d4f4cc5c4d41b8ecade6542fe0ca3019fe6c73449c24c'}, {'path': 'skills/pastoral-counseling/agents/openai.yaml', 'size': 149, 'sha256': 'ead46af03c402017dc9f3004010e9874c5d9b3a895e5f5132122d9ce3350aafc'}, {'path': 'skills/personal-counseling/SKILL.md', 'size': 1098, 'sha256': '07266d331ebd2d20be3efe897b66729619bafa47e9ae53d9f7e3b4a1e8564779'}, {'path': 'skills/personal-counseling/agents/openai.yaml', 'size': 138, 'sha256': '340d2c0c105cb72eb3858d5b4cabfd2b5022876392c8ab0e6bcbaea8d8abcba1'}, {'path': 'skills/routing-and-safety/SKILL.md', 'size': 1328, 'sha256': 'cd2d9fa5a52f5ef6b44a1bf893be074b315dfae86f15c041167a25005a10ce79'}, {'path': 'skills/routing-and-safety/agents/openai.yaml', 'size': 138, 'sha256': '3fa851e96ffd34e1140c2a08399138924c02c9e5b3ce417536805838026a13e3'}, {'path': 'skills/source-and-scripture-boundaries/SKILL.md', 'size': 2388, 'sha256': '15d5de269b4e996fff29aa46a7b2fc81338f172502c0320a0e779c704f4ce519'}, {'path': 'skills/source-and-scripture-boundaries/agents/openai.yaml', 'size': 168, 'sha256': 'da69f623ad81e9b2f6a51240bd0a755909da6a75d0989ae85d9252fcf02951b8'}, {'path': 'tools/cbc_knowledge.py', 'size': 7038, 'sha256': 'df82237986a5ffda9e026672bd4413cd7b6e7d2a306acd7b7acef5fcc226deee'}, {'path': 'tools/cbc_source_manifest.json', 'size': 22409, 'sha256': 'aaf3958b23b3e70041ce9b482f14d69e6ccbc96c92498655cda7101644da7b78'}, {'path': 'tools/corpus/02_REFERENCE_INVENTORY.md', 'size': 810, 'sha256': '84c27923de450520132c433a5dbcaaa205823ca4ce96c23fc47b27e50a88ec5c'}, {'path': 'tools/corpus/BK-01.md', 'size': 1105, 'sha256': '156d068707f0ef491dc36f5706c63682dd121cae230cc4f4653c5c759e0f1f32'}, {'path': 'tools/corpus/CUV-NT.txt', 'size': 869780, 'sha256': '24c23698450b7a9dc5c00612cfb1e12a9c6f88f39de5eb00f4ec935edc28cefa'}, {'path': 'tools/corpus/CUV-OT.txt', 'size': 2683342, 'sha256': '5b6412fa57c0c9cacc34e625aae32e25f50379e94a640e721efe8773292b934a'}, {'path': 'tools/corpus/PK-01.md', 'size': 936, 'sha256': 'cdc99c24ba27486a4c1a79dcd239818404e7d0018c78ce810369aea6978a4488'}, {'path': 'tools/corpus/PK-02.md', 'size': 1081, 'sha256': '6c6d8c07a78906d9836d2c88aa091c81ba5706dac89d43eedc0e4bd7dfa1b0b1'}, {'path': 'tools/corpus/PK-03.md', 'size': 944, 'sha256': '13d08f958a51dba31df9f960ec6af4b8e4f10cd7bad744cd5ea4af7c9aa78888'}, {'path': 'tools/corpus/PK-04.md', 'size': 845, 'sha256': 'f0f190bf61d6c9a9a2e0bc8473e158534fdd8c890613fb85765861d9dd93465f'}, {'path': 'tools/corpus/PK-05.md', 'size': 873, 'sha256': 'abd8fa059c56ce91823693dccb009d4b008f32e5293a74c55b251ef7b9b74436'}, {'path': 'tools/corpus/PK-06.md', 'size': 922, 'sha256': 'e4f413fb1861067da421e58675866ed1a6c3903255ce332113515b0a0eff065c'}, {'path': 'tools/corpus/PK-07.md', 'size': 967, 'sha256': 'a34d9e746c1db59bb08c495f151a79ac226f57984868528a28f9c38195ca27e1'}, {'path': 'tools/corpus/PK-08.md', 'size': 951, 'sha256': 'd581bc965fa18012168a0adc91d57c19cc043f17b5547922daf3fc3b428d99fc'}, {'path': 'tools/corpus/PK-09.md', 'size': 967, 'sha256': '81f67cf3467eb02619911af6b4affddc9e49a91b152df2f22cc7415db6c15c90'}, {'path': 'tools/corpus/SD-01.md', 'size': 971, 'sha256': '55cf01280ec78f405dc63c10fa5f302f1b01e98ff88fda5e08598ddba39496d0'}, {'path': 'tools/corpus/SD-02.md', 'size': 929, 'sha256': '7ff3cac6739c891fac4d89edc129f88835870051c77604df5f77db15076bd662'}, {'path': 'tools/corpus/SG-01.md', 'size': 1129, 'sha256': '712cb561b9732302e3079c24b184e0c23e753963b3fce64a82478e20c2480adc'}, {'path': 'tools/corpus/SYN-01.md', 'size': 772, 'sha256': '7700c0f555406fc8b42cbebe344e0b0c403d0281406bfda8518db5492495aa3a'}, {'path': 'tools/corpus/SYN-02.md', 'size': 776, 'sha256': '92b587be06264f2f3b628e16a5fe81f7d0fa537748c1d830cf86e65eb85f59ff'}]
EXPECTED_TREE_SHA256 = 'f70815b0f23c59b7062e74b81c4df97476566df7ba34e41d31401693c36e998a'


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
        shutil.copy2(license_path, staged / "LICENSE")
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
