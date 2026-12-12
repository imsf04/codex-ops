"""The measured candidate must bind the workspace inputs outside the plugin."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from release_v080 import _quality, cargo_hashes, digest, verify_cargo


class CargoEvidenceTests(unittest.TestCase):
    def test_workspace_inputs_bind_candidate(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'packages/codex-ops'
            kernel = source / 'rust-kernel'
            kernel.mkdir(parents=True)
            (root / 'native').mkdir()
            (kernel / 'Cargo.lock').write_text('obsolete')
            lock = root / 'Cargo.lock'
            lock.write_text('current')
            manifests = [root / 'Cargo.toml', root / 'native/Cargo.toml', kernel / 'Cargo.toml']
            for manifest in manifests:
                manifest.write_text('original')

            receipt = cargo_hashes(source)
            self.assertEqual(receipt['cargoLockSha256'], digest(lock))
            verify_cargo(source, receipt)
            quality = {'above6': 0, 'maximum': 1, 'sourceSha256': {}}
            rust = {**quality, **receipt, 'upstream': {'unchanged': True, 'sourceSha256': {}}}
            with patch('release_v080.read', side_effect=[quality, rust]):
                _quality(source)
            for path in [lock, *manifests]:
                with self.subTest(path=path):
                    original = path.read_bytes()
                    path.write_text('changed')
                    with patch('release_v080.read', side_effect=[quality, rust]):
                        with self.assertRaisesRegex(ValueError, 'Rust (lock|manifests) changed'):
                            _quality(source)
                    path.write_bytes(original)
