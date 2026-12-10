#!/usr/bin/env bash
# Build the TBA Cipher icon pack APKs from generated/android/iconpack/<palette>/ (run android.py first).
# Resource-only APK (no code): launchers find it through the icon-pack intent filters and read
# res/xml/appfilter.xml + drawable.xml. Works with Lawnchair and other launchers that take ADW/Nova icon packs.
#
# Needs: aapt, zipalign, apksigner, keytool and an android.jar (Ubuntu: apt install aapt zipalign apksigner
# android-sdk-platform-23 default-jre-headless). Output: generated/android/apk/tba-cipher-icons-<palette>.apk
#
# Signing key: $TBA_ANDROID_KEYSTORE (default ~/.local/share/tba/android-iconpack.jks), made on first run.
# Keep the same key for later builds or Android refuses the update. Never commit it.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
GEN="$HERE/generated/android"
JAR="${ANDROID_JAR:-$(ls /usr/lib/android-sdk/platforms/android-*/android.jar 2>/dev/null | sort -V | tail -1)}"
KS="${TBA_ANDROID_KEYSTORE:-$HOME/.local/share/tba/android-iconpack.jks}"
KSPASS="${TBA_ANDROID_KSPASS:-tba-cipher-iconpack}"
VERSION_CODE="${VERSION_CODE:-1}"
VERSION_NAME="${VERSION_NAME:-1.4.0-cipher.1}"
[ -f "$JAR" ] || { echo "no android.jar found (set ANDROID_JAR)" >&2; exit 1; }
for t in aapt zipalign apksigner keytool; do command -v "$t" >/dev/null || { echo "missing: $t" >&2; exit 1; }; done

if [ ! -f "$KS" ]; then
  mkdir -p "$(dirname "$KS")"
  keytool -genkeypair -keystore "$KS" -storepass "$KSPASS" -keypass "$KSPASS" -alias tba -keyalg RSA \
    -keysize 3072 -validity 10000 -dname "CN=TBA Cipher Icon Pack, O=The Black Agency" >/dev/null 2>&1
  echo "new signing key: $KS"
fi

mkdir -p "$GEN/apk"
for dir in "$GEN"/iconpack/*/; do
  key="$(basename "$dir")"
  pkg="agency.tba.cipher.icons.${key//-/}"
  name="TBA Cipher Icons ($(python3 -I -c 'import sys;print(sys.argv[1].replace("-"," ").title())' "$key"))"
  work="$(mktemp -d)"
  cat >"$work/AndroidManifest.xml" <<EOF
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$pkg"
    android:versionCode="$VERSION_CODE" android:versionName="$VERSION_NAME">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="35"/>
  <application android:hasCode="false" android:label="$name" android:icon="@drawable/ic_launcher">
    <activity android:name="android.app.Activity" android:exported="true" android:label="$name">
      <intent-filter>
        <action android:name="org.adw.launcher.THEMES"/>
        <action android:name="com.novalauncher.THEME"/>
        <action android:name="com.gau.go.launcherex.theme"/>
        <action android:name="com.anddoes.launcher.THEME"/>
        <action android:name="com.teslacoilsw.launcher.THEME"/>
        <category android:name="android.intent.category.DEFAULT"/>
      </intent-filter>
      <intent-filter>
        <action android:name="org.adw.launcher.icons.ACTION_PICK_ICON"/>
        <action android:name="com.novalauncher.THEME"/>
        <category android:name="android.intent.category.DEFAULT"/>
      </intent-filter>
    </activity>
  </application>
</manifest>
EOF
  aapt package -f -M "$work/AndroidManifest.xml" -S "$dir/res" -A "$dir/assets" -I "$JAR" -F "$work/unsigned.apk"
  zipalign -f -p 4 "$work/unsigned.apk" "$work/aligned.apk"
  out="$GEN/apk/tba-cipher-icons-$key.apk"
  apksigner sign --ks "$KS" --ks-pass "pass:$KSPASS" --ks-key-alias tba --out "$out" "$work/aligned.apk"
  apksigner verify "$out" && echo "built $out ($pkg)"
  rm -rf "$work"
done
rm -f "$GEN"/apk/*.idsig
