import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'analysis'))

MOODS = [None, 'comfort', 'healthy', 'spicy', 'quick', 'light', 'latenight', 'sharing', 'treat', 'new', 'usuals', 'trending']
PROFILES = [None, 'regular', 'bargain', 'explorer', 'professional', 'nightowl', 'healthy']


def parity_scenarios():
    """A fixed grid of prototype inputs covering every mood, profile, filter and discovery mode."""
    sc = [{'mood': m, 'profile': p} for m in MOODS for p in (None, 'regular', 'explorer')]
    sc += [{'mood': 'comfort', 'profile': p} for p in PROFILES]
    sc += [{'mood': 'treat', 'budget': b, 'profile': 'regular'} for b in ('b200', 'b300', 'b500', 'b800', 'b999')]
    sc += [{'mood': 'quick', 'eta': e, 'distance': d} for e in ('e20', 'e30', 'e45') for d in ('d2', 'd5', 'd8')]
    sc += [{'mood': 'healthy', 'diet': d, 'profile': 'healthy'} for d in ('Vegetarian', 'Non-vegetarian', 'Vegan', 'No preference')]
    sc += [{'mood': 'spicy', 'discovery': d, 'profile': 'regular'} for d in ('My usuals', 'Something new', 'Surprise me')]
    sc += [{'cuisine': c, 'profile': 'professional'} for c in ('North Indian', 'Japanese', 'Any', 'Pizza')]
    return sc


@pytest.fixture(scope='session')
def js():
    """Output of tests/js_harness.js: the website's own code, run in Node."""
    if shutil.which('node') is None:
        pytest.skip('Node.js is needed for website parity tests')
    req = json.dumps({'scenarios': parity_scenarios()})
    out = subprocess.run(['node', os.path.join(ROOT, 'tests', 'js_harness.js')], input=req,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)
