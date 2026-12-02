"""Isolated integration check; does not install packages or modify settings."""
from pathlib import Path
import tempfile,shutil,subprocess,json,os
KIT=Path(__file__).resolve().parents[1]
report={'scope':'Synthetic Zorin session fixtures using host GNOME schema XML and the actual asset .deb. Not a boot test or original Zorin ISO test.','cases':[]}
with tempfile.TemporaryDirectory(prefix='tba-iso-fixture-') as temp:
 f=Path(temp);image=f/'image';image.mkdir()
 subprocess.run(['dpkg-deb','--extract',str(KIT/'packages/tba-zorin-assets_1.0.0-1_all.deb'),str(image)],check=True)
 (image/'etc').mkdir();(image/'etc/os-release').write_text('ID=zorin\nVERSION_ID="18"\nPRETTY_NAME="SYNTHETIC ZORIN TEST FIXTURE"\n')
 schemas=image/'usr/share/glib-2.0/schemas';schemas.mkdir(parents=True)
 for p in Path('/usr/share/glib-2.0/schemas').iterdir():
  if p.name.endswith('.xml') or p.name.endswith('.gschema.override'):shutil.copyfile(p,schemas/p.name)
 session=image/'usr/share/xsessions';session.mkdir(parents=True)
 (session/'zorin.desktop').write_text('[Desktop Entry]\nName=Zorin fixture\nExec=gnome-session\nDesktopNames=zorin;GNOME;\n')
 (session/'gnome.desktop').write_text('[Desktop Entry]\nName=GNOME fixture\nExec=gnome-session\nDesktopNames=GNOME;\n')
 (session/'gdm.desktop').write_text('[Desktop Entry]\nName=GNOME greeter\nExec=gdm\nDesktopNames=GNOME-Greeter;GNOME;\n')
 (schemas/'99_zorin_fixture.gschema.override').write_text("[org.gnome.desktop.interface:zorin]\nicon-theme='OldFixture'\n[org.gnome.desktop.background:GNOME]\npicture-uri='file:///old-fixture.png'\n")
 def command(profile,output):return ['python3',str(KIT/'build_defaults_deb.py'),'--image-root',str(image),'--output-dir',str(output),'--profile',profile]
 for profile in ['redline','signal','blackout']:
  output=f/profile;cmd=command(profile,output)
  p=subprocess.run(cmd,capture_output=True,text=True)
  if p.returncode:raise RuntimeError(p.stderr)
  result=json.loads(p.stdout);assert result['installed'] is False
  assert result['desktop_names']==['zorin'],result
  extracted=f/('default-'+profile);subprocess.run(['dpkg-deb','--extract',result['package'],str(extracted)],check=True)
  default=(extracted/'usr/share/glib-2.0/schemas/99_zzzz_tba-zorin.gschema.override').read_text()
  assert 'GNOME-Greeter' not in default and ':GNOME]' not in default
  assert '[org.gnome.desktop.interface]\n' not in default
  # Recompile only inside fixture, then verify a greeter fallback is unaffected.
  staged=f/('check-'+profile);shutil.copytree(schemas,staged)
  (staged/'99_zzzz_tba-zorin.gschema.override').write_text(default)
  subprocess.run(['glib-compile-schemas','--strict',str(staged)],check=True)
  env=os.environ.copy();env.update(GSETTINGS_BACKEND='memory',GSETTINGS_SCHEMA_DIR=str(staged),XDG_CURRENT_DESKTOP='GNOME-Greeter:GNOME')
  probe=subprocess.run(['gsettings','--schemadir',str(staged),'get','org.gnome.desktop.background','picture-uri'],capture_output=True,text=True,env=env,check=True)
  assert probe.stdout.strip()=="'file:///old-fixture.png'",probe.stdout
  report['cases'].append({'profile':profile,'effective_default_checks':result['effective_default_checks'],'desktop_names':result['desktop_names'],'compile_and_deb':'passed','generic_GNOME_and_greeter_excluded':True,'greeter_fallback_unchanged':True})
  if profile=='redline':
   again=subprocess.run(cmd,capture_output=True,text=True);assert again.returncode!=0 and 'already exists' in again.stderr
   report['existing_output_refusal']='passed'
 (image/'etc/os-release').write_text('ID=debian\nVERSION_ID="13"\n')
 p=subprocess.run(command('redline',f/'invalid'),capture_output=True,text=True)
 assert p.returncode!=0 and not (f/'invalid').exists();report['non_zorin_refusal']='passed'
 (image/'etc/os-release').write_text('ID=zorin\nVERSION_ID="18"\n')
 (session/'zorin.desktop').rename(session/'zorin.disabled')
 p=subprocess.run(command('redline',f/'generic'),capture_output=True,text=True)
 assert p.returncode!=0 and 'primary DesktopNames' in p.stderr and not (f/'generic').exists()
 report['generic_GNOME_only_refusal']='passed'
 (session/'zorin.disabled').rename(session/'zorin.desktop')
 (image/'usr/share/backgrounds/tba/redline-cinematic.png').unlink()
 p=subprocess.run(command('redline',f/'missing'),capture_output=True,text=True)
 assert p.returncode!=0 and 'missing' in p.stderr and not (f/'missing').exists();report['missing_asset_refusal']='passed'
report['host_installed_packages_changed']=False
(KIT/'evidence/defaults-fixture-check.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
