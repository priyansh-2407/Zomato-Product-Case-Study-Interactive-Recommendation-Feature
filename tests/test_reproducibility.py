"""Regenerating the synthetic data from the seeded generator must give byte-identical files."""
import filecmp
import os
import subprocess
import sys

from conftest import ROOT


def test_generator_reproduces_committed_data(tmp_path):
    env = {**os.environ, 'TMZ_DATA_DIR': str(tmp_path)}
    subprocess.run([sys.executable, os.path.join(ROOT, 'src', 'data_generation.py')], env=env,
                   check=True, capture_output=True)
    for t in ('users', 'restaurants', 'orders', 'sessions', 'experiments'):
        assert filecmp.cmp(tmp_path / f'{t}.csv', os.path.join(ROOT, 'data', f'{t}.csv'), shallow=False), t
