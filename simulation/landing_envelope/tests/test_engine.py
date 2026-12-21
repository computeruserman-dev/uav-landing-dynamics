"""Compile and exercise the R1 contact and integration tests."""
import pathlib
import subprocess
import tempfile
import unittest


class Contact(unittest.TestCase):
    def test_solver(self):
        source = pathlib.Path(__file__).with_suffix('.cpp')
        with tempfile.TemporaryDirectory() as tmp:
            exe = pathlib.Path(tmp) / 'test'
            subprocess.run(['clang++', '-std=c++17', '-O3', '-ffp-contract=off',
                            str(source), '-o', str(exe)], check=True)
            subprocess.run([str(exe)], check=True)
