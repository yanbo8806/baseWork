"""Verify a pipe delivery archive in one streaming pass without extracting it."""
import argparse
import hashlib
import json
import tarfile
from pathlib import Path, PurePosixPath

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', required=True, help='Uncompressed handoff directory beside its .tar.gz')
    folder = Path(parser.parse_args().folder).resolve()
    archive = folder.with_name(folder.name + '.tar.gz')
    checksum = (folder / 'SHA256SUMS.json').read_bytes()
    expected = json.loads(checksum)
    seen = set()
    forbidden = {'bootstrap-admin.json', 'private-env.json', 'qa-accounts.json', '.env', 'database.sql', 'compose.env'}
    prefix = folder.name + '/'
    with tarfile.open(archive, 'r|gz') as packed:
        for member in packed:
            if member.isdir():
                continue
            if not member.isfile() or not member.name.startswith(prefix):
                raise ValueError('Unexpected archive member')
            relative = member.name[len(prefix):]
            path = PurePosixPath(relative)
            if path.is_absolute() or '..' in path.parts or relative in seen or path.name in forbidden:
                raise ValueError('Unsafe, duplicate or private entry: ' + relative)
            seen.add(relative)
            stream = packed.extractfile(member)
            if relative == 'SHA256SUMS.json':
                if stream.read() != checksum:
                    raise ValueError('Checksum manifest changed')
                continue
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(chunk)
            if digest.hexdigest() != expected.get(relative):
                raise ValueError('Checksum mismatch: ' + relative)
    if seen != set(expected) | {'SHA256SUMS.json'}:
        raise ValueError('Archive file set differs from manifest')
    print('Verified ' + str(len(expected)) + ' files; no QA credentials, deployment secret files or database snapshots.')
    print('Archive bytes: ' + str(archive.stat().st_size))

if __name__ == '__main__':
    main()
