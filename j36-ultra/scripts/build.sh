#!/bin/bash
# Usage: JAVA_HOME=... BUILD_TOOLS=.../build-tools/30.0.3 ANDROID_JAR=.../android.jar KEYSTORE=path/kidmode.jks ./build.sh
# Always keep the same KEYSTORE: with a different one, Android refuses to update the installed app.
set -eo pipefail
: "${JAVA_HOME:?}" "${BUILD_TOOLS:?}" "${ANDROID_JAR:?}" "${KEYSTORE:?}"; PATH="$JAVA_HOME/bin:$PATH"
H="$(cd "$(dirname "$0")" && pwd)"; O="$H/../out"; mkdir -p "$O"; W="$(mktemp -d)"; mkdir -p "$W/c" "$W/res/xml"; cd "$H/../app"
javac -nowarn -source 8 -target 8 -bootclasspath "$ANDROID_JAR" -d "$W/c" src/peque/kid/*.java
find "$W/c" -name '*.class' -print0 | xargs -0 "$BUILD_TOOLS/d8" --min-api 22 --lib "$ANDROID_JAR" --output "$W"
python3 "$H/mkaxml.py" AndroidManifest.xml "$W/AndroidManifest.xml" "$ANDROID_JAR"
python3 "$H/mkaxml.py" res/xml/g.xml "$W/res/xml/g.xml" "$ANDROID_JAR"; python3 "$H/mkarsc.py" "$W/resources.arsc"
(cd "$W"; zip -q -0 a.apk resources.arsc; zip -q a.apk AndroidManifest.xml classes.dex res/xml/g.xml)
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -storepass android -alias kid -keyalg RSA -keysize 2048 -validity 10000 -dname CN=KidMode
"$BUILD_TOOLS/apksigner" sign --ks "$KEYSTORE" --ks-pass pass:android --min-sdk-version 22 --out "$O/KidMode.apk" "$W/a.apk"
"$BUILD_TOOLS/apksigner" verify --min-sdk-version 22 "$O/KidMode.apk" && echo "Done: $O/KidMode.apk"
