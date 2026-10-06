"""Exercise the actual DumpProto executable with generated and shipped protos.

Run after building DumpProto; all fixture writes stay in an isolated build folder.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]

def run(exe, directory, *args):
    return subprocess.run([str(exe), *map(str, args)], cwd=directory,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dump', type=Path, required=True)
    options = parser.parse_args()
    exe = options.dump.resolve()
    scratch_root = ROOT / 'm2dev-client-src/build/proto-check'
    scratch_root.mkdir(parents=True, exist_ok=True)
    source = (ROOT / 'm2dev-server/share/conf/mob_proto.txt').read_bytes().splitlines()
    levels = [255, 256, 300]
    # Column order: VNUM, NAME, RANK, TYPE, BATTLE_TYPE, LEVEL.
    fixtures = []
    for i, level in enumerate(levels):
        fields = source[i + 1].split(b'\t')
        fields[0], fields[5] = str(900001 + i).encode(), str(level).encode()
        fixtures.append(b'\t'.join(fields))
    with tempfile.TemporaryDirectory(dir=scratch_root) as directory:
        scratch = Path(directory)
        (scratch / 'mob_proto.txt').write_bytes(b'\n'.join([source[0], *fixtures]) + b'\n')
        compiled = run(exe, scratch)
        assert compiled.returncode == 0, compiled.stderr[-1000:]
        proto = scratch / 'mob_proto'
        data = proto.read_bytes()
        magic, count, data_size = struct.unpack_from('<III', data)
        assert magic == 0x32504d4d and count == 3 and data_size == len(data) - 12
        assert struct.unpack_from('<I', data, 24)[0] == 3 * 336
        verified = run(exe, scratch, '--verify-mob', proto)
        assert verified.returncode == 0, verified.stderr
        for i, level in enumerate(levels):
            assert f'90000{i + 1} '.encode() in verified.stdout
            assert f'level {level}\n'.encode() in verified.stdout.replace(b'\r\n', b'\n')
        print('Generated MMP2: 255/256/300 levels survived text -> encrypted LZO -> record decode')

        malformed = scratch / 'bad_mob_proto'
        cases = [data[:8], data[:-1]]
        wrong_count = bytearray(data)
        struct.pack_into('<I', wrong_count, 4, 4)
        cases.append(wrong_count)
        bad_size = bytearray(data)
        struct.pack_into('<I', bad_size, 16, 0xffffffff)
        cases.append(bad_size)
        damaged_payload = bytearray(data)
        damaged_payload[32:40] = b'\xff' * 8
        cases.append(damaged_payload)
        for value in cases:
            malformed.write_bytes(value)
            result = run(exe, scratch, '--verify-mob', malformed)
            assert result.returncode == 1, (result.returncode, result.stderr)
        print('Truncation, count mismatch, encrypted-size overflow and corrupt payload rejected')

        invalid = fixtures[0].split(b'\t')
        invalid[5] = b'65536'
        (scratch / 'mob_proto.txt').write_bytes(b'\n'.join([source[0], b'\t'.join(invalid)]) + b'\n')
        result = run(exe, scratch)
        assert result.returncode == 1, 'Invalid level was reported as a successful build'
        assert proto.read_bytes() == data, 'Failed build overwrote the valid proto'
        print('Invalid text level rejected without overwriting the existing proto')

        legacy_files = sorted((ROOT / 'm2dev-client/assets/locale/locale').glob('*/mob_proto'))
        checked = 0
        for legacy in legacy_files:
            if legacy.read_bytes()[:4] != b'MMPT':
                continue
            result = run(exe, scratch, '--verify-mob', legacy)
            assert result.returncode == 0, (legacy, result.stderr[-1000:])
            checked += 1
        assert checked, 'No shipped MMPT fixtures found'
        print(f'Existing MMPT proto files decoded: {checked}')

if __name__ == '__main__':
    main()
