"""Run actual rebuilt Windows tools against isolated language fixtures."""
import argparse
from pathlib import Path
import struct, subprocess, tempfile

ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pack', type=Path, required=True)
    parser.add_argument('--dump', type=Path, required=True)
    args = parser.parse_args()
    scratch = ROOT/'m2dev-server-src/build/locale-tool-tests'
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        temp = Path(directory)
        source = temp/'fixture'
        for lang in ('en', 'tr', 'common', 'de', 'ae', 'cz'):
            folder = source/'locale'/lang
            folder.mkdir(parents=True)
            (folder/'test.txt').write_text(lang)
        (source/'root').mkdir()
        (source/'root'/'test.py').write_text('pass\n')
        subprocess.run([str(args.pack.resolve()), '--input', str(source), '--output', str(temp)],
                       cwd=temp, check=True, capture_output=True)
        count, = struct.unpack_from('<Q', (temp/'fixture.pck').read_bytes())
        if count != 4:
            raise RuntimeError(f'PackMaker shipped unsupported languages: {count} entries')

        conf=ROOT/'m2dev-server/share/conf'
        for kind in ('item', 'mob'):
            proto=(conf/f'{kind}_proto.txt').read_bytes().splitlines()
            (temp/f'{kind}_proto.txt').write_bytes(b'\n'.join(proto[:3])+b'\n')
            names=(conf/f'{kind}_names.txt').read_bytes().splitlines()
            (temp/f'{kind}_names.txt').write_bytes(b'\n'.join(names[:3])+b'\n')
            for lang in ('en','tr','de','cz','../ae'):
                if '/' in lang: continue
                (temp/f'{kind}_names_{lang}.txt').write_bytes(b'\n'.join(names[:3])+b'\n')
        result=subprocess.run([str(args.dump.resolve())],cwd=temp,capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors='replace'))
        for lang in ('en','tr'):
            for kind in ('item','mob'):
                if not (temp/'locale'/lang/f'{kind}_proto').is_file():
                    raise RuntimeError(f'Missing supported proto: {lang}/{kind}')
        for lang in ('de','cz','ae'):
            if (temp/'locale'/lang).exists():
                raise RuntimeError(f'Unsupported proto output: {lang}')
    print('Real PackMaker and DumpProto: TR/EN/common shipped, unsupported language inputs ignored')


if __name__ == '__main__':
    main()
