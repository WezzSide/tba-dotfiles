#!/usr/bin/env python3
"""Build image-specific TBA desktop defaults; never install or change host settings.
Run inside Cubic after installing tba-zorin-assets. Uses only Python stdlib,
gsettings, glib-compile-schemas and dpkg-deb, all already supplied by GNOME systems.
"""
from __future__ import annotations
import argparse, configparser, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

VERSION=os.environ.get('TBA_VERSION', '1.1.0-1')
MAINTAINER=os.environ.get('TBA_MAINTAINER','THE BLACK AGENCY <tba@localhost>')
OVERRIDE='99_zzzz_tba-zorin.gschema.override'
PROFILES={'redline':'TBA-Redline','signal':'TBA-Signal','blackout':'TBA-Blackout','void-black':'TBA-Void-Black'}
SCHEMAS={'org.gnome.desktop.background','org.gnome.desktop.interface','org.gnome.desktop.sound'}

class BuildError(RuntimeError):pass

def run(cmd,env=None):
    p=subprocess.run(cmd,env=env,text=True,capture_output=True,timeout=90)
    if p.returncode:raise BuildError(f"Command failed: {' '.join(cmd)}\n{p.stderr.strip()}")
    return p.stdout.strip()

def ini(path):
    p=configparser.ConfigParser(interpolation=None,strict=False);p.optionxform=str
    p.read(path,encoding='utf-8');return p

def source_path(root,relative):
    path=root/relative
    if not path.resolve().is_relative_to(root):raise BuildError(f'Image symlink escapes root: {relative}')
    return path

def os_info(root):
    p=source_path(root,'etc/os-release')
    if not p.is_file():raise BuildError('Image has no /etc/os-release.')
    d={}
    for line in p.read_text().splitlines():
        if '=' in line and not line.startswith('#'):
            k,v=line.split('=',1);d[k]=v.strip('"\'')
    if d.get('ID')!='zorin' or d.get('VERSION_ID','').split('.')[0] not in {'17','18'}:
        raise BuildError('Defaults builder targets Zorin OS 17/18. Supply the extracted Zorin image as --image-root or run inside Cubic.')
    return d

def sessions(root,explicit):
    names=set(); combos=set();found=[];candidates=[]
    for folder in ['usr/share/xsessions','usr/share/wayland-sessions']:
        for path in sorted(source_path(root,folder).glob('*.desktop')):
            if not path.resolve().is_relative_to(root):raise BuildError('Session link escapes image root.')
            p=ini(path)
            if not p.has_section('Desktop Entry'):continue
            entry=p['Desktop Entry']
            identity=' '.join([path.name,entry.get('Name',''),entry.get('Exec','')]).lower()
            if any(x in identity for x in ['greeter','initial-setup','gdm']):continue
            tokens=[x for x in re.split('[;:]',entry.get('DesktopNames','')) if x]
            if not any(('gnome' in x.lower() or 'zorin' in x.lower()) for x in tokens):continue
            if not all(re.fullmatch(r'[A-Za-z0-9_.-]+',x) for x in tokens):raise BuildError(f'Unexpected DesktopNames in {path}')
            candidates.append({'file':str(path.relative_to(root)),'desktop_names':tokens,'zorin_session':('zorin' in identity or any('zorin' in t.lower() for t in tokens))})
    # Prefer the requested Zorin desktop over other installed sessions. Target
    # its first runtime token, preserving GLib's case-sensitive lookup order.
    chosen=[c for c in candidates if 'zorin' in c['desktop_names'][0].lower()]
    for item in chosen:
        tokens=item['desktop_names'];names.add(tokens[0]);combos.add(':'.join(tokens));found.append(item)
    for n in explicit:
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',n) or any(x in n.lower() for x in ['gdm','greeter','initial-setup']):raise BuildError('Invalid or greeter desktop name.')
        names.add(n);combos.add(n)
    if not names:raise BuildError('No Zorin-specific primary DesktopNames identifier found. Inspect the image session files; provide --desktop-name only when the exact runtime identifier and its scope are confirmed.')
    return sorted(names),sorted(combos),found

def discover_keys(directory):
    result={}
    for p in directory.glob('*.xml'):
        # Zorin 18 ships org.gnome.Extensions.gschema.xml with a doubled '<?'; GLib accepts it, ElementTree does not.
        try:tree=ET.parse(p)
        except ET.ParseError:continue
        for schema in tree.findall('.//schema'):
            sid=schema.attrib.get('id')
            if sid in SCHEMAS:result[sid]={k.attrib['name'] for k in schema.findall('key')}
    return result

def write(path,text,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text);path.chmod(mode)

def build(args):
    for command in ['glib-compile-schemas','gsettings','dpkg-deb']:
        if not shutil.which(command):raise BuildError(f'Missing build dependency: {command}')
    root=args.image_root.resolve();system=os_info(root)
    schema_dir=source_path(root,'usr/share/glib-2.0/schemas')
    if not schema_dir.is_dir():raise BuildError('Image schema directory missing.')
    names,combos,observed=sessions(root,args.desktop_name)
    selected=PROFILES[args.profile]
    wallpaper=f'/usr/share/backgrounds/tba/{args.profile}-vector-4k.png'
    expected_paths=[wallpaper.lstrip('/'),f'usr/share/themes/{selected}/index.theme',f'usr/share/icons/{selected}/index.theme','usr/share/sounds/TBA/index.theme']
    for value in expected_paths:
        if not source_path(root,value).is_file():raise BuildError(f'Install tba-zorin-assets inside the image first; missing {value}')
    desired={
      'org.gnome.desktop.background':{'picture-uri':repr('file://'+wallpaper),'picture-uri-dark':repr('file://'+wallpaper),'picture-options':"'zoom'"},
      'org.gnome.desktop.interface':{'color-scheme':"'prefer-dark'",'icon-theme':repr(selected),'gtk-theme':repr(selected),'cursor-theme':repr(selected)},
      'org.gnome.desktop.sound':{'theme-name':"'TBA'"}}
    actual=discover_keys(schema_dir);skipped=[]
    for schema in list(desired):
        for key in list(desired[schema]):
            if key not in actual.get(schema,set()):
                if key=='picture-uri-dark':skipped.append(schema+' '+key);del desired[schema][key]
                else:raise BuildError(f'Image is missing required schema key: {schema} {key}')
    existing_groups=[]
    for p in sorted(schema_dir.glob('*.gschema.override')):
        if p.name==OVERRIDE:continue
        parsed=ini(p)
        existing_groups += [{'file':p.name,'group':g} for g in parsed.sections() if g.split(':',1)[0] in SCHEMAS]
    content='# THE BLACK AGENCY: image-specific, user-overridable defaults.\n# Desktop name matching is case-sensitive. No generic/greeter defaults.\n'
    for schema,values in desired.items():
        for name in names:
            content+='\n['+schema+':'+name+']\n'+'\n'.join(k+'='+v for k,v in values.items())+'\n'
    # Opt-in: the login screen runs as its own desktop, GNOME-Greeter. Only the cursor and icon theme are
    # set there; the greeter's wallpaper and widgets come from the GDM resource in tba-zorin-boot.
    greeter={'org.gnome.desktop.interface':{k:desired['org.gnome.desktop.interface'][k] for k in ('cursor-theme','icon-theme')}} if args.greeter else {}
    for schema,values in greeter.items():
        content+='\n['+schema+':GNOME-Greeter]\n'+'\n'.join(k+'='+v for k,v in values.items())+'\n'
    args.output_dir.mkdir(parents=True,exist_ok=True)
    output=args.output_dir/f'tba-zorin-defaults_{VERSION}_all.deb'
    if output.exists():raise BuildError(f'Output already exists: {output}; choose a new output directory.')
    with tempfile.TemporaryDirectory(prefix='tba-defaults-build-') as temp:
        temp=Path(temp);stage=temp/'schemas';stage.mkdir()
        for source in schema_dir.iterdir():
            if not (source.name.endswith('.xml') or source.name.endswith('.gschema.override')):continue
            if source.name==OVERRIDE:continue
            if not source.resolve().is_relative_to(root):raise BuildError('Schema source link escapes image root.')
            if source.is_file():shutil.copyfile(source,stage/source.name)
        write(stage/OVERRIDE,content)
        run(['glib-compile-schemas','--strict','--dry-run',str(stage)])
        run(['glib-compile-schemas','--strict',str(stage)])
        validation=[]
        for desktop in sorted(set(combos+names)):
            env=os.environ.copy();env['GSETTINGS_SCHEMA_DIR']=str(stage);env['GSETTINGS_BACKEND']='memory';env['XDG_CURRENT_DESKTOP']=desktop
            for schema,values in desired.items():
                for key,value in values.items():
                    observed_value=run(['gsettings','--schemadir',str(stage),'get',schema,key],env=env)
                    if observed_value!=value:raise BuildError(f'Effective default differs for {desktop} / {schema} {key}: expected {value}, got {observed_value}')
                    validation.append({'desktop':desktop,'schema':schema,'key':key,'value':observed_value})
        for desktop in (['GNOME-Greeter','GNOME-Greeter:GNOME'] if greeter else []):
            env=os.environ.copy();env['GSETTINGS_SCHEMA_DIR']=str(stage);env['GSETTINGS_BACKEND']='memory';env['XDG_CURRENT_DESKTOP']=desktop
            for schema,values in greeter.items():
                for key,value in values.items():
                    observed_value=run(['gsettings','--schemadir',str(stage),'get',schema,key],env=env)
                    if observed_value!=value:raise BuildError(f'Greeter default differs for {desktop} / {schema} {key}: expected {value}, got {observed_value}')
                    validation.append({'desktop':desktop,'schema':schema,'key':key,'value':observed_value})
        package=temp/'package'
        control=f'''Package: tba-zorin-defaults
Version: {VERSION}
Section: x11
Priority: optional
Architecture: all
Maintainer: {MAINTAINER}
Depends: tba-zorin-assets (= {VERSION}), libglib2.0-bin, gsettings-desktop-schemas
Description: THE BLACK AGENCY {args.profile} defaults for selected GNOME sessions
 Image-specific user-overridable defaults for wallpaper, GTK3, icons,
 cursors, native dark preference and the event sound theme.
 No kernel, bootloader, login-manager or user dconf database changes.
'''
        write(package/'DEBIAN/control',control)
        write(package/'usr/share/glib-2.0/schemas'/OVERRIDE,content)
        postinst='''#!/bin/sh
set -eu
case "${1:-}" in
  configure|triggered) glib-compile-schemas /usr/share/glib-2.0/schemas ;;
esac
exit 0
'''
        postrm='''#!/bin/sh
set -eu
case "${1:-}" in
  remove|purge|disappear)
    if command -v glib-compile-schemas >/dev/null 2>&1; then
      glib-compile-schemas /usr/share/glib-2.0/schemas
    fi
    ;;
esac
exit 0
'''
        write(package/'DEBIAN/postinst',postinst,0o755);write(package/'DEBIAN/postrm',postrm,0o755)
        for f in ['postinst','postrm']:run(['sh','-n',str(package/'DEBIAN'/f)])
        evidence={'profile':args.profile,'image_os':system,'session_files':observed,'desktop_names':names,'session_combinations':combos,'existing_groups':existing_groups,'skipped_optional_keys':skipped,'effective_defaults_verified':validation,'scope':'Read-only image inspection and isolated schema compilation. No live ISO boot or installation test. No host settings changed.'}
        write(package/'usr/share/doc/tba-zorin-defaults/build-report.json',json.dumps(evidence,indent=2)+'\n')
        for directory in package.rglob('*'):
            if directory.is_dir():directory.chmod(0o755)
        run(['dpkg-deb','--root-owner-group','-Zxz','-z6','--build',str(package),str(output.resolve())])
    digest=hashlib.sha256(output.read_bytes()).hexdigest()
    (args.output_dir/(output.name+'.sha256')).write_text(digest+'  '+output.name+'\n')
    evidence['package_path']=str(output);evidence['sha256']=digest;evidence['bytes']=output.stat().st_size
    (args.output_dir/'defaults-build-report.json').write_text(json.dumps(evidence,indent=2)+'\n')
    return {'package':str(output),'sha256':digest,'bytes':output.stat().st_size,'profile':args.profile,'desktop_names':names,'effective_default_checks':len(validation),'installed':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image-root',type=Path,default=Path('/'),help='Read-only root of the extracted image. Inside Cubic use the default /.')
    p.add_argument('--output-dir',type=Path,default=Path('packages'))
    p.add_argument('--profile',choices=PROFILES,default='void-black')
    p.add_argument('--greeter',action='store_true',help='Also set the cursor and icon theme for the login screen (GNOME-Greeter).')
    p.add_argument('--desktop-name',action='append',default=[],help='Additional exact runtime desktop identifier, only if confirmed from the target image.')
    args=p.parse_args()
    try:print(json.dumps(build(args),indent=2))
    except (BuildError,OSError,ValueError,ET.ParseError) as e:p.exit(1,'TBA: '+str(e)+'\n')
if __name__=='__main__':main()
