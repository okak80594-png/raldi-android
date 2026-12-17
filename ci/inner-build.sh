#!/usr/bin/env bash
# Runs inside the game-ci Unity container as root.
set -uo pipefail

LC=/opt/unity/Editor/Data/Resources/Licensing/Client/Unity.Licensing.Client
PROJECT=/project/RaldiModded18_Android

if "$LC" --help 2>&1 | grep -q -- '--include-personal'; then
  FLAGS="--activate-all --include-personal"
else
  FLAGS="--activate-all"
fi

echo "=== ACTIVATE ($FLAGS)"
ACT=$(mktemp)
for i in 1 2 3; do
  "$LC" $FLAGS --username "$UNITY_EMAIL" --password "$UNITY_PASSWORD" 2>&1 | tee "$ACT"
  if grep -qE 'Activation processed successfully|Serial number assigned to|ASSIGN_SEAT' "$ACT"; then
    break
  fi
  echo "=== activation attempt $i did not report a seat, retrying"
  sleep 20
done

if ! grep -qE 'Activation processed successfully|Serial number assigned to|ASSIGN_SEAT' "$ACT"; then
  echo "=== ACTIVATION FAILED"
  cat "$ACT"
  exit 3
fi
echo "=== ACTIVATION OK"

echo "=== BUILD"
unity-editor -nographics -quit -batchmode -accept-apiupdate -logFile /dev/stdout \
  -projectPath "$PROJECT" \
  -buildTarget Android \
  -executeMethod RaldiBuild.PerformBuild
RC=$?
echo "=== BUILD EXIT $RC"

echo "=== RETURN LICENSE"
RET=$(mktemp)
"$LC" --return-ulf 2>&1 | tee "$RET" || true
if grep -q 'Ulf license file not found' "$RET"; then
  echo "=== RETURN VIA EDITOR"
  unity-editor -nographics -quit -batchmode -logFile /dev/stdout -returnlicense \
    -username "$UNITY_EMAIL" -password "$UNITY_PASSWORD" \
    -projectPath "$PROJECT" 2>&1 | tail -30 || true
fi

echo "=== OUTPUT"
ls -la "$PROJECT/build/Android" 2>/dev/null || echo "no build output"
exit $RC
