#!/usr/bin/env python3
"""Offline, fail-closed public inventory check. No publishing or legal judgment."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import unicodedata
import zipfile

ALLOWED = {'original', 'generic_method', 'licensed_component'}
BLOCKED_COMPONENTS = {'.git', 'private', 'private_sources', 'private-sources',
                      'source_catalogs', 'source-catalogs', 'quarantine',
                      'private-edition.md', 'private-transport', '.env', '__pycache__'}
BLOCKED_SUFFIX = {'.tar', '.gz', '.tgz', '.bz2', '.xz', '.7z', '.rar', '.zst',
                  '.docx', '.xlsx', '.pptx', '.odt', '.ods', '.epub', '.jar', '.whl'}
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_MEMBERS = 10000
MAX_DEPTH = 3
HEX256 = re.compile(r'[0-9a-f]{64}\Z')
PRIVATE_SOURCE_MARKER = re.compile(rb'(?m)^\s*(?:<!--\s*|#\s*)PUBLICATION_SCOPE:\s*PRIVATE_SOURCE\s*(?:-->)?\s*$')
DRAFT_MARKER = 'public-edition-draft.md'
HEX1 = re.compile(r'[0-9a-f]{40}\Z')


def fingerprints(data: bytes) -> dict:
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
            'git_blob_sha1': hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()}


def validate_fingerprints(data: bytes, entry: dict) -> None:
    """Never accept a malformed or mismatched field based on a matching second hash."""
    if (type(entry.get('bytes')) is not int or entry['bytes'] < 0 or
        not isinstance(entry.get('sha256'), str) or not HEX256.fullmatch(entry['sha256']) or
        not isinstance(entry.get('git_blob_sha1'), str) or not HEX1.fullmatch(entry['git_blob_sha1'])):
        raise ValueError('invalid fingerprint format')
    if any(entry[k] != v for k, v in fingerprints(data).items()):
        raise ValueError('fingerprint mismatch')


def safe_path(name: str) -> str:
    if (not name or name.startswith('/') or '\\' in name or ':' in name or
        any(ord(c) < 32 or ord(c) == 127 for c in name) or
        any(x in {'', '.', '..'} for x in name.split('/'))):
        raise ValueError(f'unsafe path: {name!r}')
    return name


def pathkey(name: str) -> str:
    return unicodedata.normalize('NFC', name).casefold()


def unique_paths(names):
    seen = set()
    for name in names:
        k = pathkey(safe_path(name))
        if k in seen:
            raise ValueError(f'duplicate/colliding path: {name}')
        seen.add(k)


def blocked(name: str) -> bool:
    parts = [pathkey(p) for p in PurePosixPath(name).parts]
    return any(p in BLOCKED_COMPONENTS or p.startswith(('.env.', 'private-transport.', 'private_edition.')) for p in parts)


def read_tree(root: Path) -> dict[str, bytes]:
    if not root.is_dir() or root.is_symlink():
        raise ValueError('root must be a regular staging directory')
    out = {}; total = 0
    for p in sorted(root.rglob('*')):
        n = safe_path(p.relative_to(root).as_posix())
        if p.is_symlink():
            raise ValueError(f'symlink: {n}')
        if blocked(n):
            raise ValueError(f'private/unsafe path: {n}')
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError(f'nonregular path: {n}')
        if p.stat().st_size > MAX_FILE:
            raise ValueError(f'oversized file: {n}')
        b = p.read_bytes(); total += len(b)
        if len(out) >= MAX_MEMBERS or total > MAX_TOTAL:
            raise ValueError('staging inventory exceeds bounds; review in bounded groups')
        out[n] = b
    unique_paths(out)
    if not out:
        raise ValueError('empty inventory')
    return out


def archive_members(name: str, data: bytes, depth: int) -> dict[str, bytes] | None:
    # ZIP containers include Office formats. Only an explicit .zip is supported here;
    # other formats require separate review/extraction rather than an opaque pass.
    iszip = zipfile.is_zipfile(io.BytesIO(data))
    suffix = PurePosixPath(name).suffix.casefold()
    if suffix in BLOCKED_SUFFIX or data.startswith((b'\x1f\x8b', b'7z\xbc\xaf\x27\x1c', b'Rar!', b'BZh', b'\xfd7zXZ\x00')):
        raise ValueError(f'unsupported archive/container: {name}')
    if suffix == '.zip' and not iszip:
        raise ValueError(f'invalid ZIP: {name}')
    if not iszip:
        return None
    if suffix != '.zip' or depth >= MAX_DEPTH:
        raise ValueError(f'unsupported/nested archive: {name}')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        info = z.infolist()
        if len(info) > MAX_MEMBERS or sum(x.file_size for x in info) > MAX_TOTAL:
            raise ValueError('ZIP inventory exceeds bounds')
        names = [safe_path(x.filename.rstrip('/')) for x in info]
        unique_paths(names)
        result = {}
        for x, n in zip(info, names):
            mode = (x.external_attr >> 16) & 0xFFFF
            if blocked(n) or stat.S_ISLNK(mode) or x.flag_bits & 1:
                raise ValueError(f'private, symlink or encrypted ZIP member: {n}')
            if x.is_dir():
                continue
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                raise ValueError(f'nonregular ZIP member: {n}')
            if x.file_size > MAX_FILE:
                raise ValueError(f'oversized ZIP member: {n}')
            result[n] = z.read(x)
        if not result:
            raise ValueError('empty ZIP')
        return result


def draft_entries(files: dict[str, bytes], depth=0, budget=None) -> dict:
    if budget is None:
        budget = [0, 0]
    out = {}
    for name, data in files.items():
        budget[0] += 1; budget[1] += len(data)
        if budget[0] > MAX_MEMBERS or budget[1] > MAX_TOTAL:
            raise ValueError('recursive inventory exceeds bounds')
        e = {**fingerprints(data), 'classification': 'unreviewed',
             'decision': 'hold', 'origin_rights_evidence': '', 'manual_review_evidence': ''}
        members = archive_members(name, data, depth)
        if members is not None:
            e['members'] = draft_entries(members, depth+1, budget)
        out[name] = e
    return out


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def verify_entries(files: dict[str, bytes], approved: dict, depth=0, budget=None, prefix='', denied=frozenset()) -> int:
    if budget is None:
        budget = [0, 0]
    if not isinstance(approved, dict) or set(files) != set(approved):
        raise ValueError(f'inventory path mismatch at {prefix or "root"}')
    count = 0
    for name, data in files.items():
        label = prefix + name
        budget[0] += 1; budget[1] += len(data)
        if budget[0] > MAX_MEMBERS or budget[1] > MAX_TOTAL:
            raise ValueError('recursive inventory exceeds bounds')
        if blocked(name) or pathkey(PurePosixPath(name).name) == DRAFT_MARKER:
            raise ValueError(f'private/draft/unsafe file: {label}')
        if PRIVATE_SOURCE_MARKER.search(data) or hashlib.sha256(data).hexdigest() in denied:
            raise ValueError(f'restricted source fingerprint or marker: {label}')
        e = approved[name]
        if not isinstance(e, dict):
            raise ValueError(f'malformed entry: {label}')
        try:
            validate_fingerprints(data, e)
        except ValueError as ex:
            raise ValueError(f'{label}: {ex}') from ex
        if (e.get('classification') not in ALLOWED or e.get('decision') != 'public' or
            not nonempty(e.get('origin_rights_evidence')) or not nonempty(e.get('manual_review_evidence'))):
            raise ValueError(f'held/unreviewed or missing evidence: {label}')
        members = archive_members(name, data, depth)
        if members is not None:
            count += verify_entries(members, e.get('members'), depth+1, budget, label+'!/', denied)
        elif 'members' in e:
            raise ValueError(f'unexpected member manifest: {label}')
        count += 1
    return count


def inventory(root: Path) -> dict:
    return {'schema': 1, 'audience': 'public-candidate', 'files': draft_entries(read_tree(root))}


def audit(root: Path, manifest: dict, denied=frozenset()) -> int:
    if manifest.get('schema') != 1 or manifest.get('audience') != 'public':
        raise ValueError('not an explicit public review manifest')
    return verify_entries(read_tree(root), manifest.get('files'), denied=denied)


def unique_json(pairs):
    d = {}
    for key, value in pairs:
        if key in d:
            raise ValueError(f'duplicate JSON key: {key}')
        d[key] = value
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['inventory', 'audit'])
    p.add_argument('root', type=Path); p.add_argument('manifest', type=Path)
    p.add_argument('--denylist', type=Path, help='Private list of known restricted SHA-256 values')
    args = p.parse_args()
    try:
        if args.manifest.resolve().is_relative_to(args.root.resolve()):
            raise ValueError('private manifest must be outside public staging tree')
        if args.action == 'inventory':
            data = inventory(args.root)
            with args.manifest.open('x', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
            print('DRAFT: every entry held; manual rights/content review required.')
        else:
            m = json.loads(args.manifest.read_text(encoding='utf-8'), object_pairs_hook=unique_json)
            denied = frozenset()
            if args.denylist is not None:
                if args.denylist.resolve().is_relative_to(args.root.resolve()):
                    raise ValueError('denylist must remain outside public staging tree')
                d = json.loads(args.denylist.read_text(encoding='utf-8'), object_pairs_hook=unique_json)
                if d.get('schema') != 1 or not isinstance(d.get('sha256'), list) or not d['sha256'] or any(not isinstance(x,str) or not HEX256.fullmatch(x) for x in d['sha256']):
                    raise ValueError('invalid denylist')
                denied = frozenset(d['sha256'])
            n = audit(args.root, m, denied)
            print(f'TECHNICAL MATCH: {n} files/archive members. Not a legal or publishing authorization.')
    except (ValueError, OSError, zipfile.BadZipFile, RuntimeError) as e:
        p.exit(1, f'BLOCKED: {e}\n')

if __name__ == '__main__':
    main()
