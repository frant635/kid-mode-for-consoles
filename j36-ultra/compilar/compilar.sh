#!/bin/bash
# Uso: JAVA_HOME=... BUILD_TOOLS=.../build-tools ANDROID_JAR=.../android.jar CLAVE=ruta/kid.jks ./compilar.sh
# Conserva siempre la misma CLAVE: con otra, Android no deja actualizar la aplicacion ya instalada.
set -eo pipefail
: "${JAVA_HOME:?}" "${BUILD_TOOLS:?}" "${ANDROID_JAR:?}" "${CLAVE:?}"; PATH="$JAVA_HOME/bin:$PATH"
H="$(cd "$(dirname "$0")" && pwd)"; O="$H/../salida"; mkdir -p "$O"; W="$(mktemp -d)"; mkdir -p "$W/c" "$W/res/xml"; cd "$H/../app"
javac -nowarn -source 8 -target 8 -bootclasspath "$ANDROID_JAR" -d "$W/c" src/peque/kid/*.java
find "$W/c" -name '*.class' -print0 | xargs -0 "$BUILD_TOOLS/d8" --min-api 22 --lib "$ANDROID_JAR" --output "$W"
python3 "$H/mkaxml.py" AndroidManifest.xml "$W/AndroidManifest.xml" "$ANDROID_JAR"
python3 "$H/mkaxml.py" res/xml/g.xml "$W/res/xml/g.xml" "$ANDROID_JAR"; python3 "$H/mkarsc.py" "$W/resources.arsc"
(cd "$W"; zip -q -0 a.apk resources.arsc; zip -q a.apk AndroidManifest.xml classes.dex res/xml/g.xml)
[ -f "$CLAVE" ] || keytool -genkeypair -keystore "$CLAVE" -storepass android -alias kid -keyalg RSA -keysize 2048 -validity 10000 -dname CN=ModoKid
"$BUILD_TOOLS/apksigner" sign --ks "$CLAVE" --ks-pass pass:android --min-sdk-version 22 --out "$O/ModoKid.apk" "$W/a.apk"
"$BUILD_TOOLS/apksigner" verify --min-sdk-version 22 "$O/ModoKid.apk" && echo "Listo: $O/ModoKid.apk"
