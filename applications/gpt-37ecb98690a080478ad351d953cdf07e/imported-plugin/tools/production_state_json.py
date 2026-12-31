"""Structured direct-local adapter for the unchanged production-state CLI helpers."""

import argparse
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace


OPERATIONS = {
    'state-check': ('state', {'source_revision': None, 'derived_revision': None, 'derived_status': 'CURRENT'}),
    'asset-check': ('assets', {'required': '', 'available': ''}),
    'compatibility': ('compat', {'required': '', 'supported': '', 'partial': ''}),
    'package-check': ('package', {'required': '', 'present': ''}),
    'provenance': ('provenance', dict.fromkeys(('artifact_id', 'source_project', 'source_revision', 'scene_id', 'scene_revision'))),
    'execution-state': ('execution', {'status': 'FAILED', 'evidence': 'none'}),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=OPERATIONS)
    operation = parser.parse_args().operation
    function_name, defaults = OPERATIONS[operation]
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict) or set(payload) - set(defaults):
            raise ValueError('INPUT_FIELDS_INVALID')
        values = defaults | payload
        if any(not isinstance(value, str) for value in values.values()):
            raise ValueError('INPUT_FIELDS_INVALID')
        if operation == 'execution-state' and values['status'] not in {'SUCCEEDED', 'FAILED', 'PARTIAL'}:
            raise ValueError('INPUT_STATUS_INVALID')
    except ValueError:
        json.dump({'operation': operation, 'status': 'NOT_VERIFIED', 'issue': 'INPUT_INVALID'}, sys.stdout)
        print()
        return
    legacy = Path(__file__).resolve().parent.parent / 'scripts' / 'production_engine.py'
    runpy.run_path(str(legacy))[function_name](SimpleNamespace(**values))


if __name__ == '__main__':
    main()
