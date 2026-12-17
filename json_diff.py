"""Compare JSON structures with deterministic JSON Pointer paths."""

import argparse
import json
import sys
from pathlib import Path


def pointer(parent, key):
    return parent + '/' + str(key).replace('~', '~0').replace('/', '~1')


def differences(before, after, path=''):
    if type(before) is not type(after):
        return [{'kind': 'changed', 'path': path, 'before': before, 'after': after}]
    result = []
    if isinstance(before, dict):
        for key in sorted(before.keys() | after.keys()):
            child = pointer(path, key)
            if key not in before:
                result.append({'kind': 'added', 'path': child, 'after': after[key]})
            elif key not in after:
                result.append({'kind': 'removed', 'path': child, 'before': before[key]})
            else:
                result.extend(differences(before[key], after[key], child))
    elif isinstance(before, list):
        for index in range(max(len(before), len(after))):
            child = pointer(path, index)
            if index >= len(before):
                result.append({'kind': 'added', 'path': child, 'after': after[index]})
            elif index >= len(after):
                result.append({'kind': 'removed', 'path': child, 'before': before[index]})
            else:
                result.extend(differences(before[index], after[index], child))
    elif before != after:
        result.append({'kind': 'changed', 'path': path, 'before': before, 'after': after})
    return result


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate object key: {key}')
        result[key] = value
    return result


def load(path):
    def invalid_constant(value):
        raise ValueError(f'Invalid JSON constant: {value}')
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=reject_duplicates, parse_constant=invalid_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('--json', action='store_true', dest='json_output')
    args = parser.parse_args()
    try:
        changes = differences(load(args.before), load(args.after))
    except (OSError, ValueError, RecursionError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    if args.json_output:
        print(json.dumps(changes, indent=2, ensure_ascii=False))
    else:
        for change in changes:
            values = {key: value for key, value in change.items() if key not in ('path', 'kind')}
            print(f"{change['kind']:7} {change['path'] or '<root>'}: {json.dumps(values, ensure_ascii=False)}")
        print(f'{len(changes)} differences')
    return int(bool(changes))


if __name__ == '__main__':
    raise SystemExit(main())
