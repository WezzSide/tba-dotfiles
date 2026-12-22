#!/usr/bin/env python3
"""Build a system-path TBA asset payload; never install it or modify the host.

Python 3.10+, dpkg-deb, standard library only. Every copied source must match
its SHA256SUMS entry. The output is a Debian data package, not a bootable ISO.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PACKAGE = 'tba-zorin-assets'
VERSION = os.environ.get('TBA_VERSION', '1.1.0-1')
MAINTAINER = os.environ.get('TBA_MAINTAINER', 'THE BLACK AGENCY <tba@localhost>')
FILENAME = f'{PACKAGE}_{VERSION}_all.deb'
EPOCH = int(datetime.datetime(2026, 11, 18, tzinfo=datetime.timezone.utc).timestamp())


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def reject_links(path: Path) -> None:
    for element in (path, *path.parents):
        if element.is_symlink():
            raise ValueError(f'Symbolic links are not accepted: {element}')


def load_manifest(source: Path) -> dict[str, str]:
    reject_links(source / 'SHA256SUMS')
    entries = {}
    for line in (source / 'SHA256SUMS').read_text().splitlines():
        expected, relative = line.split('  ', 1)
        candidate = Path(relative)
        if candidate.is_absolute() or '..' in candidate.parts or relative in entries:
            raise ValueError(f'Invalid manifest path: {relative}')
        if len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
            raise ValueError(f'Invalid manifest hash: {relative}')
        entries[relative] = expected
    return entries


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    path.chmod(0o644)


def build(source: Path, output: Path) -> dict:
    source = source.absolute()
    output = output.absolute()
    reject_links(source)
    reject_links(output)
    if not source.is_dir():
        raise ValueError(f'Asset root does not exist: {source}')
    if not shutil.which('dpkg-deb'):
        raise ValueError('dpkg-deb must already be installed; this builder downloads nothing.')
    manifest = load_manifest(source)
    output.mkdir(parents=True, exist_ok=True)
    destination = output / FILENAME
    reject_links(destination)
    # The script owns one named build output; an interrupted build never replaces it.
    with tempfile.TemporaryDirectory(prefix='tba-assets-build-', dir=output) as tmp:
        work = Path(tmp)
        stage = work / 'root'
        stage.mkdir()
        copies = {}

        def copy_file(relative: Path, installed: Path) -> None:
            if relative.is_absolute() or installed.is_absolute() or '..' in relative.parts or '..' in installed.parts:
                raise ValueError('Package-relative paths required')
            src = source / relative
            reject_links(src)
            key = relative.as_posix()
            if not src.is_file() or key not in manifest or digest(src) != manifest[key]:
                raise ValueError(f'Source missing or SHA-256 mismatch: {key}')
            dst = stage / installed
            if installed.as_posix() in copies or dst.exists():
                raise ValueError(f'Duplicate payload destination: {installed}')
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(0o644)
            copies[installed.as_posix()] = {'source': key, 'sha256': manifest[key]}

        def copy_tree(relative: str, installed: str) -> None:
            folder = source / relative
            reject_links(folder)
            if not folder.is_dir():
                raise ValueError(f'Missing asset folder: {relative}')
            for entry in sorted(folder.rglob('*')):
                reject_links(entry)
                if entry.is_file():
                    copy_file(entry.relative_to(source), Path(installed) / entry.relative_to(folder))
                elif not entry.is_dir():
                    raise ValueError(f'Nonregular source: {entry}')

        for name in ('TBA-Redline', 'TBA-Signal', 'TBA-Blackout', 'TBA-Void-Black'):
            copy_tree('icons/' + name, 'usr/share/icons/' + name)
            copy_tree('themes/' + name, 'usr/share/themes/' + name)
        # The source keeps every alias icon and cursor as a full copy, so a ZIP extraction needs no
        # links. A package can link them: one real file per distinct content, the rest relative links.
        linked = 0
        for name in ('TBA-Redline', 'TBA-Signal', 'TBA-Blackout', 'TBA-Void-Black'):
            first = {}
            files = [f for f in (stage / 'usr/share/icons' / name).rglob('*') if f.is_file()]
            for entry in sorted(files, key=lambda f: (not f.name.startswith('tba-'), f.as_posix())):
                content = digest(entry)
                if content in first:
                    entry.unlink()
                    entry.symlink_to(os.path.relpath(first[content], entry.parent))
                    linked += 1
                else:
                    first[content] = entry
        copy_tree('sounds/TBA', 'usr/share/sounds/TBA')
        # the login screen background is compiled into tba-zorin-boot, it is not a desktop wallpaper
        wallpapers = sorted(p for p in (source / 'wallpapers').glob('*.png') if p.name != 'void-black-login-4k.png')
        if len(wallpapers) != 23:
            raise ValueError(f'Expected 23 wallpaper PNGs from release 1.1.0, found {len(wallpapers)}')
        for wallpaper in wallpapers:
            copy_file(wallpaper.relative_to(source), Path('usr/share/backgrounds/tba') / wallpaper.name)
        for folder in ('branding', 'terminal', 'boot'):
            copy_tree(folder, 'usr/share/tba-zorin/' + folder)
        # Source documentation remains named as source documentation; it is not
        # an instruction to run the earlier per-user installer in a chroot.
        copy_file(Path('docs/INSTALLATION.md'), Path('usr/share/tba-zorin/source-desktop-docs/INSTALLATION.md'))
        copy_file(Path('docs/COMPATIBILITY.md'), Path('usr/share/tba-zorin/source-desktop-docs/COMPATIBILITY.md'))
        copy_file(Path('source/IMAGE-PROMPTS.md'), Path('usr/share/tba-zorin/source-desktop-docs/IMAGE-PROMPTS.md'))
        copy_file(Path('docs/PACKAGES.md'), Path('usr/share/doc/tba-zorin-assets/PACKAGES.md'))
        copy_file(Path('branding/void-black/mark.svg'), Path('usr/share/icons/hicolor/scalable/apps/tba-zorin.svg'))
        copy_file(Path('START-HERE.html'), Path('usr/share/tba-zorin/START-HERE.html'))
        copy_file(Path('docs/PROVENANCE.md'), Path('usr/share/doc/tba-zorin-assets/PROVENANCE.md'))
        copy_file(Path('source/source-inventory.json'), Path('usr/share/doc/tba-zorin-assets/source-inventory.json'))

        registry = ET.Element('wallpapers')
        for wallpaper in wallpapers:
            entry = ET.SubElement(registry, 'wallpaper', {'deleted': 'false'})
            ET.SubElement(entry, 'name').text = 'THE BLACK AGENCY — ' + wallpaper.stem.replace('-', ' ').title()
            ET.SubElement(entry, 'filename').text = '/usr/share/backgrounds/tba/' + wallpaper.name
            ET.SubElement(entry, 'options').text = 'zoom'
            ET.SubElement(entry, 'pcolor').text = '#050608'
            ET.SubElement(entry, 'scolor').text = '#050608'
            ET.SubElement(entry, 'shade_type').text = 'solid'
        ET.indent(registry, space='  ')
        write(stage / 'usr/share/gnome-background-properties/tba.xml',
              '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">\n' + ET.tostring(registry, encoding='unicode') + '\n')
        write(stage / 'usr/share/applications/tba-zorin-collection.desktop', '''[Desktop Entry]
Type=Application
Name=THE BLACK AGENCY — Desktop Collection
Comment=View the TBA appearance collection and artwork
Exec=xdg-open /usr/share/tba-zorin/START-HERE.html
Icon=tba-zorin
Terminal=false
Categories=Settings;DesktopSettings;
StartupNotify=false
''')
        write(stage / 'usr/share/doc/tba-zorin-assets/README', '''THE BLACK AGENCY — ISO asset payload 1.1.0

This data package installs artwork and appearance files to system-wide paths.
It does not set desktop preferences, enable extensions, create accounts,
install applications, register a boot theme, or change a running user session.
The separate ISO defaults builder supplies target-appropriate desktop defaults.

The browser gallery and source-desktop-docs are preserved reference material
from the original per-user collection. Its install.sh instructions apply to
that original collection, not to this Debian payload or the Cubic chroot.
Use the ISO integration kit guide when producing an installation image.

All copied sources were verified against the original collection's SHA256SUMS.
No proprietary Zorin binaries, Pro entitlement or original ISO is bundled.
''')
        write(stage / 'usr/share/doc/tba-zorin-assets/source-integrity.json',
              json.dumps({'source_release': 'TBA-Zorin-Desktop-1.1.0',
                          'source_manifest_sha256': digest(source / 'SHA256SUMS'),
                          'copied_files': copies}, indent=2) + '\n')
        payload = sorted(x for x in stage.rglob('*') if x.is_file() and not x.is_symlink())
        size_kib = (sum(x.stat().st_size for x in payload) + 1023) // 1024
        write(stage / 'DEBIAN/control', f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Section: x11
Priority: optional
Maintainer: {MAINTAINER}
Installed-Size: {size_kib}
Description: THE BLACK AGENCY desktop artwork for a personal Zorin image
 System-path wallpapers, theme files, icons, cursors, terminal presets,
 event sounds, static boot artwork and a self-contained collection preview.
 This package contains only appearance data and has no maintainer scripts.
 Desktop defaults and ISO generation are separate integration steps.
''')
        md5_lines = [hashlib.md5(x.read_bytes()).hexdigest() + '  ' + x.relative_to(stage).as_posix()
                     for x in payload]
        write(stage / 'DEBIAN/md5sums', '\n'.join(md5_lines) + '\n')
        for entry in sorted(stage.rglob('*'), reverse=True):
            if entry.is_symlink():
                os.utime(entry, (EPOCH, EPOCH), follow_symlinks=False)
                continue
            entry.chmod(0o755 if entry.is_dir() else 0o644)
            os.utime(entry, (EPOCH, EPOCH))
        stage.chmod(0o755)
        os.utime(stage, (EPOCH, EPOCH))
        built = work / FILENAME
        env = dict(os.environ, SOURCE_DATE_EPOCH=str(EPOCH))
        command = ['dpkg-deb', '--root-owner-group', '--uniform-compression', '-Zxz', '-z6', '--build', str(stage), str(built)]
        subprocess.run(command, check=True, capture_output=True, text=True, env=env)
        extracted = work / 'extracted'
        subprocess.run(['dpkg-deb', '--extract', str(built), str(extracted)], check=True, capture_output=True)
        fields = subprocess.run(['dpkg-deb', '--field', str(built)], check=True, capture_output=True, text=True).stdout
        for name, entry in copies.items():
            if digest(extracted / name) != entry['sha256']:
                raise ValueError(f'Extracted payload differs from its source: {name}')
        registry_actual = ET.parse(extracted / 'usr/share/gnome-background-properties/tba.xml').getroot()
        entries = registry_actual.findall('wallpaper')
        if len(entries) != 23:
            raise ValueError('Background registry has an incorrect entry count')
        for entry in entries:
            filename = entry.findtext('filename')
            if not filename or not (extracted / filename.lstrip('/')).is_file():
                raise ValueError(f'Broken wallpaper registry reference: {filename}')
        validator = shutil.which('desktop-file-validate')
        if validator:
            subprocess.run([validator, str(extracted / 'usr/share/applications/tba-zorin-collection.desktop')], check=True, capture_output=True)
        extracted_files = [x for x in extracted.rglob('*') if x.is_file() and not x.is_symlink()]
        if len(extracted_files) != len(payload):
            raise ValueError('Extracted payload file count does not match staged payload')
        os.replace(built, destination)
        return {
            'package': FILENAME, 'sha256': digest(destination), 'bytes': destination.stat().st_size,
            'payload_files': len(payload), 'source_files_verified': len(copies),
            'wallpaper_registry_entries': len(entries), 'metadata': fields,
            'source_manifest_sha256': digest(source / 'SHA256SUMS'),
            'validation': {
                'dpkg_build': 'passed', 'dpkg_extract': 'passed',
                'all_copied_source_hashes': 'passed', 'all_extracted_source_hashes': 'passed',
                'wallpaper_references': '23 passed',
                'desktop_entry': 'passed' if validator else 'validator unavailable',
                'maintainer_scripts': 'none', 'host_installation': 'not performed',
                'iso_build': 'not performed', 'live_desktop': 'not tested',
            },
            'source_date_epoch': EPOCH,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets-root', type=Path, required=True, help='Extracted TBA-Zorin-Desktop-1.1.0 with SHA256SUMS')
    parser.add_argument('--output-dir', type=Path, default=HERE / 'packages')
    parser.add_argument('--evidence', type=Path, help='Optional build validation JSON output')
    args = parser.parse_args()
    try:
        report = build(args.assets_root, args.output_dir)
        if args.evidence:
            reject_links(args.evidence.absolute())
            write(args.evidence.absolute(), json.dumps(report, indent=2) + '\n')
        print(json.dumps(report, indent=2))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, 'TBA asset package build failed: ' + str(exc) + '\n')


if __name__ == '__main__':
    raise SystemExit(main())
