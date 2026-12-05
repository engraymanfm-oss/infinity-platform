#!/usr/bin/env bash
# بناء Infinity.apk محليًا بأدوات SDK مباشرة (بلا Gradle)، بنفس مسار مختبر العطور.
# يحتاج: JDK 17 + build-tools (aapt2/d8/zipalign/apksigner) + platforms;android-34.
set -euo pipefail

TOOLS="${TOOLS:-/workspace/tmp/apk}"
JDK="$TOOLS/jdk-17.0.21.1+2"
BT="$TOOLS/sdk/android-14"
PLATFORM="$TOOLS/sdk/android-34/android.jar"
PROJECT="${PROJECT:-/workspace/work/infinity-platform}"
APP="$PROJECT/android/app"
WORK="${WORK:-/workspace/work/tmp/infbuild}"
OUT="${OUT:-/workspace/downloads/Infinity-Platform.apk}"
PKG="com.theengineer.infinity"
VERSION_CODE="${VERSION_CODE:-10}"
VERSION_NAME="${VERSION_NAME:-2.8}"

export JAVA_HOME="$JDK"
export PATH="$JDK/bin:$PATH"

rm -rf "$WORK"
mkdir -p "$WORK/gen" "$WORK/classes" "$WORK/dex" "$WORK/res"

# 1) مانيفست البناء: aapt2 يحتاج package داخل <manifest> (AGP يضيفه تلقائيًا)
python3 - "$APP/src/main/AndroidManifest.xml" "$WORK/AndroidManifest.xml" "$PKG" <<'PY'
import sys, re
src, dst, pkg = sys.argv[1], sys.argv[2], sys.argv[3]
xml = open(src, encoding='utf-8').read()
xml = re.sub(r'<manifest\s', '<manifest package="%s" ' % pkg, xml, count=1)
open(dst, 'w', encoding='utf-8').write(xml)
PY

# 2) الموارد
"$BT/aapt2" compile --dir "$APP/src/main/res" -o "$WORK/res/resources.zip"

# 3) الربط + توليد R.java
"$BT/aapt2" link \
  -o "$WORK/base.apk" \
  -I "$PLATFORM" \
  --manifest "$WORK/AndroidManifest.xml" \
  -R "$WORK/res/resources.zip" \
  --java "$WORK/gen" \
  --min-sdk-version 24 \
  --target-sdk-version 34 \
  --version-code "$VERSION_CODE" \
  --version-name "$VERSION_NAME" \
  --auto-add-overlay

# 4) جافا
find "$APP/src/main/java" "$WORK/gen" -name '*.java' > "$WORK/sources.txt"
javac -nowarn -source 8 -target 8 -classpath "$PLATFORM" -d "$WORK/classes" @"$WORK/sources.txt"

# 5) dex
"$BT/d8" --lib "$PLATFORM" --min-api 24 --output "$WORK/dex" \
  $(find "$WORK/classes" -name '*.class')

# 6) ضم classes.dex داخل الـ APK
python3 - "$WORK/base.apk" "$WORK/dex/classes.dex" "$WORK/app-unsigned.apk" <<'PY'
import sys, zipfile, shutil
base, dex, out = sys.argv[1], sys.argv[2], sys.argv[3]
shutil.copyfile(base, out)
with zipfile.ZipFile(out, 'a', zipfile.ZIP_DEFLATED) as z:
    z.write(dex, 'classes.dex')
PY

# 7) محاذاة وتوقيع
"$BT/zipalign" -f -p 4 "$WORK/app-unsigned.apk" "$WORK/app-aligned.apk"
"$BT/apksigner" sign \
  --ks /workspace/tmp/apk/build/debug.keystore \
  --ks-pass pass:android --key-pass pass:android \
  --ks-key-alias androiddebugkey \
  --min-sdk-version 24 \
  --out "$OUT" "$WORK/app-aligned.apk"
"$BT/apksigner" verify --print-certs "$OUT" | head -4

echo "=== badging ==="
"$BT/aapt" dump badging "$OUT" | head -6
echo "=== output: $OUT ==="
ls -l "$OUT"
sha256sum "$OUT"
