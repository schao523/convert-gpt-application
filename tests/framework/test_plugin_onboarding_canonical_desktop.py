from dataclasses import asdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from obvious_one_plugin_framework import plugin_authoring
from obvious_one_plugin_framework.plugin_onboarding import desktop_adoption as profile
from obvious_one_plugin_framework.plugin_onboarding.contract import OnboardingError
from obvious_one_plugin_framework.plugin_onboarding.materialize import prepare_plugin_zip_marketplace
from tests.framework.plugin_onboarding_fixtures import (
    _default_files, canonical_bytes, write_publication_decisions,
)


class CanonicalDesktopAdoptionTests(unittest.TestCase):
    def test_intake_build_and_overlay_tamper(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            repository = root / "workbench"
            checkout = Path(__file__).resolve().parents[2]
            shutil.copytree(
                checkout / "applications" / "plugin-builder",
                repository / "applications" / "plugin-builder",
            )
            catalog = repository / "marketplaces" / "obvious-one.json"
            catalog.parent.mkdir()
            catalog.write_bytes(canonical_bytes({
                "schema_version": 2,
                "marketplace_id": "obvious-one",
                "applications": [{
                    "application_config": "applications/plugin-builder/conversion.json",
                    "distribution_contract": "applications/plugin-builder/openclaw/distribution.json",
                    "targets": {
                        "codex": {"mode": "build", "destination": "plugins/plugin-builder"},
                        "openclaw": {"mode": "not_applicable"},
                    },
                }],
            }))
            source = root / "source"
            files = _default_files()
            for path in ("plugin.json", ".codex-plugin/plugin.json"):
                manifest = json.loads(files[path])
                manifest["name"] = profile.PLUGIN_ID
                manifest["version"] = profile.VERSION
                manifest["author"]["name"] = profile.AUTHOR
                interface = (manifest["extensions"]["com.openai"]["interface"]
                             if path == "plugin.json" else manifest["interface"])
                interface["developerName"] = profile.AUTHOR
                files[path] = canonical_bytes(manifest)
            pdf_paths = ("docs/first.pdf", "docs/second.pdf")
            files.update({path: b"%PDF-1.0\n\xff\n" for path in pdf_paths})
            files.update({f"docs/note-{index}.md": b"Test note.\n" for index in range(10)})
            for path, data in files.items():
                member = source / path
                member.parent.mkdir(parents=True, exist_ok=True)
                member.write_bytes(data)
            archive = root / "fixture.zip"
            digest = plugin_authoring.write_deterministic_zip(source, archive)
            inventory = plugin_authoring.inventory_archive(archive)
            pdfs = {path: sha256(files[path]).hexdigest() for path in pdf_paths}
            decisions = write_publication_decisions(root / "decisions.json", overrides={
                "plugin_id": profile.PLUGIN_ID, "version": profile.VERSION,
                "author": profile.AUTHOR, "codex_destination": f"plugins/{profile.PLUGIN_ID}",
                "third_party_content": "INCLUDED_WITH_PLUGIN_NOTICES",
            })
            with patch.object(profile, "ARCHIVE_SHA256", digest), patch.dict(profile.PDFS, pdfs, clear=True):
                record = {
                    "schema": profile.SCHEMA, "plugin_id": profile.PLUGIN_ID,
                    "version": profile.VERSION, "author": profile.AUTHOR,
                    "archive_sha256": digest, "members": [asdict(m) for m in inventory.members],
                    "executable_files": [], "dependency_files": [], "rights": profile.rights_record(),
                }
                adoption = root / "adoption.json"
                adoption.write_bytes(canonical_bytes(record))
                with self.assertRaisesRegex(OnboardingError, "approval_required"):
                    profile.inspect_desktop_adoption(archive, adoption)
                record["approval"] = {
                    "confirmed_by": profile.AUTHOR, "decision": "APPROVED",
                    "record_sha256": sha256(canonical_bytes(record)).hexdigest(),
                }
                adoption.write_bytes(canonical_bytes(record))
                tampered_archive = root / "tampered.zip"
                tampered_archive.write_bytes(archive.read_bytes() + b"changed")
                with self.assertRaisesRegex(OnboardingError, "archive_sha256_mismatch"):
                    profile.inspect_desktop_adoption(tampered_archive, adoption)
                output = root / "proposal"
                result = prepare_plugin_zip_marketplace(
                    archive, None, decisions, repository,
                    output, legacy_adoption=adoption,
                )
                self.assertEqual(result.status, "PASS")
            application = output / "application"
            spec = importlib.util.spec_from_file_location(
                "desktop_fixture_builder", application / "scripts" / "build_marketplace_release.py"
            )
            builder = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(builder)
            first = builder.build(application, root / "first")
            second = builder.build(application, root / "second")
            self.assertEqual(plugin_authoring.tree_manifest(first), plugin_authoring.tree_manifest(second))
            self.assertEqual(len(plugin_authoring.tree_manifest(first)), 17)
            for path, data in files.items():
                self.assertEqual((first / path).read_bytes(), data)
            notice = application / "THIRD_PARTY_NOTICES.md"
            self.assertIn("does not apply to these PDFs", notice.read_text(encoding="utf-8"))
            notice.write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "release_overlay_digest_mismatch"):
                builder.build(application, root / "tampered")
