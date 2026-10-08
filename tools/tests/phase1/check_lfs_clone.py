"""Verify current branch LFS assets by downloading them into a fresh sparse clone."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]

def git(*args, cwd=ROOT, input_text=None, env=None):
    result = subprocess.run(['git', *args], cwd=cwd, input=input_text, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env=env, timeout=900)
    if result.returncode:
        raise RuntimeError(result.stderr[-4000:])
    return result.stdout.strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume-clone', type=Path, help='Resume a clone created by a previous timed-out run')
    options = parser.parse_args()
    branch = git('branch', '--show-current')
    assets = []
    for line in git('lfs', 'ls-files', '-l').splitlines():
        oid, _, name = line.split(' ', 2)
        assets.append((oid, name))
    assert assets, 'No LFS assets in current revision'
    parent = ROOT / 'm2dev-server-src/build/lfs-check'
    parent.mkdir(parents=True, exist_ok=True)
    clone = options.resume_clone.resolve() if options.resume_clone else Path(tempfile.mkdtemp(prefix='clone-', dir=parent))
    if options.resume_clone:
        assert clone.is_relative_to(parent.resolve()) and (clone / '.git').is_dir(), 'Unexpected clone location'
    skip_smudge = dict(os.environ, GIT_LFS_SKIP_SMUDGE='1')
    if not options.resume_clone:
        git('clone', '--depth=1', '--filter=blob:none', '--no-checkout', '--single-branch',
            '--branch', branch, 'https://github.com/CeyhunOzcorapsiz/M2DEV.git', str(clone),
            env=skip_smudge)
    git('sparse-checkout', 'set', '--no-cone', '--stdin', cwd=clone,
        input_text='/.gitattributes\n' + '\n'.join('/' + name for _, name in assets) + '\n',
        env=skip_smudge)
    git('checkout', branch, cwd=clone, env=skip_smudge)
    # This clone has its own empty .git/lfs object cache: the origin must supply every object.
    git('lfs', 'pull', cwd=clone)
    for oid, name in assets:
        value = (clone / name).read_bytes()
        assert hashlib.sha256(value).hexdigest() == oid, name
        assert not value.startswith(b'version https://git-lfs.github.com/spec/v1'), name
    # A full-repository fsck requires non-LFS Git blobs omitted by blob:none.
    # The SHA256 check above verifies every downloaded asset against its LFS OID.
    print(f'Fresh sparse clone downloaded and hash-verified {len(assets)} LFS assets')
    print(f'Clone retained for inspection: {clone}')

if __name__ == '__main__':
    main()
