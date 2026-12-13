#!/usr/bin/env bash
# Observe the upstream yt-dlp metadata CLI with synthetic data only.
set -euo pipefail

work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
cd "$work"
export HOME="$work"
export XDG_CACHE_HOME="$work/cache"

cat > fixture.json <<'JSON'
{"id":"gyte-canary","title":"GYTE compatibility fixture","url":"https://example.invalid/video.mp4","webpage_url":"https://example.invalid/watch/gyte-canary","ext":"mp4","protocol":"https","format_id":"fixture","extractor":"generic","extractor_key":"Generic"}
JSON

# Suppress local config, caching and media operations; the reserved URL is
# never extracted. Any unexpected connection would hit a local-only proxy.
if ! actual="$(yt-dlp --ignore-config --no-cache-dir --proxy http://127.0.0.1:9 \
    --simulate --skip-download --no-playlist --load-info-json fixture.json \
    --print '%(id)s|%(title)s|%(ext)s')"; then
  printf '%s\n' 'Canary: yt-dlp failed to read local fixture metadata.' >&2
  exit 1
fi

if [[ "$actual" != 'gyte-canary|GYTE compatibility fixture|mp4' ]]; then
  printf 'Canary: unexpected metadata output: %s\n' "$actual" >&2
  exit 1
fi
if [[ -n "$(find . -type f ! -path './fixture.json' -print -quit)" ]]; then
  printf '%s\n' 'Canary: the metadata-only probe unexpectedly wrote a file.' >&2
  exit 1
fi
printf 'Canary: local metadata contract OK (%s).\n' "$actual"
