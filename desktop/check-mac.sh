#!/bin/bash
# Check the extracted app a user actually receives. This never changes the app.
set -euo pipefail
app=${1:?Usage: check-mac.sh /path/to/CUEFORM.app [--report]}
mode=${2:-strict}
[[ "$mode" == strict || "$mode" == --report ]] || exit 2
[[ "$(uname -s)" == Darwin && -d "$app/Contents" ]] || exit 2

codesign --verify --deep --strict --verbose=2 "$app"
engine="$app/Contents/Resources/studio-engine/studio-engine"
codesign --verify --strict "$engine"
failed=0
for item in "$app" "$engine"; do
  details=$(codesign --display --verbose=4 "$item" 2>&1)
  grep -E '^(Identifier|Signature|TeamIdentifier|Authority|Timestamp|CodeDirectory)=' <<<"$details" || true
  if ! grep -q '^Authority=Developer ID Application:' <<<"$details"; then
    echo "Missing Developer ID Application signature on $item"
    failed=1
  fi
done
if ! xcrun stapler validate "$app"; then failed=1; fi
if ! spctl --assess --type execute --verbose=4 "$app"; then failed=1; fi
if command -v syspolicy_check >/dev/null; then
  if ! syspolicy_check distribution "$app"; then failed=1; fi
fi
if (( failed )); then
  echo '::warning::Mac distribution checks failed. Do not label this app as Apple-verified.'
  [[ "$mode" == --report ]] || exit 1
else
  echo "Developer ID, notarization ticket and system policy checks passed."
fi
