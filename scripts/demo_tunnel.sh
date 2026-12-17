#!/usr/bin/env bash
# Share the running application through a Cloudflare quick tunnel (no account)
# and open a page with a QR code of the public URL, for screen sharing, and the
# code map.
#
# Expects the application on 127.0.0.1:8000 (`make docker-up`; `make demo-tunnel`
# does both). The tunnel lives as long as this script: Ctrl+C closes it, the
# container keeps running (`make docker-stop`).
#
# Only the web interface and its API are reachable: the MCP endpoint refuses any
# Host other than localhost (DNS rebinding protection, api/app.py).
#
# Environment:
#   DEMO_SUFFIX  appended to the tunnel URL in the QR code (default "?demo",
#                the one-click scenarios menu; DEMO_SUFFIX= for the plain page)
set -euo pipefail

LOCAL_URL="http://127.0.0.1:8000"
# The code map, opened next to the QR code for the jury's questions.
CODE_MAP_URL="http://seance.localhost:8000/carte_du_code.html"
OUTPUT_DIR="dist/demo"
LOG_FILE="$OUTPUT_DIR/cloudflared.log"
QR_FILE="$OUTPUT_DIR/qr.svg"
PAGE_FILE="$OUTPUT_DIR/qr.html"
DEMO_SUFFIX="${DEMO_SUFFIX-?demo}"

mkdir -p "$OUTPUT_DIR"

if ! curl -fs -o /dev/null "$LOCAL_URL/api/couverture"; then
    echo "L'application ne répond pas sur $LOCAL_URL : make docker-up" >&2
    exit 1
fi

if command -v qrencode >/dev/null; then
    make_qr() { qrencode -t SVG -m 2 -o "$QR_FILE" "$1"; }
elif command -v uvx >/dev/null; then
    make_qr() { uvx --from segno segno --border 2 --output "$QR_FILE" "$1"; }
else
    echo "Ni qrencode ni uvx : impossible de générer le QR code." >&2
    exit 1
fi

cloudflared tunnel --no-autoupdate --url "$LOCAL_URL" >"$LOG_FILE" 2>&1 &
tunnel_pid=$!
trap 'kill "$tunnel_pid" 2>/dev/null || true; echo; echo "Tunnel fermé."' EXIT

echo "Ouverture du tunnel..."
tunnel_url=""
for _ in $(seq 1 30); do
    tunnel_url=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOG_FILE" | head -n 1 || true)
    [ -n "$tunnel_url" ] && break
    kill -0 "$tunnel_pid" 2>/dev/null || { echo "cloudflared s'est arrêté, voir $LOG_FILE" >&2; exit 1; }
    sleep 1
done
if [ -z "$tunnel_url" ]; then
    echo "Pas d'URL après 30 s, voir $LOG_FILE" >&2
    exit 1
fi

# The new subdomain takes a few seconds to resolve and route.
echo "Attente de $tunnel_url ..."
reachable=0
for _ in $(seq 1 30); do
    if curl -fs -o /dev/null --max-time 5 "$tunnel_url/api/couverture"; then
        reachable=1
        break
    fi
    sleep 2
done
if [ "$reachable" -eq 0 ]; then
    echo "Attention : $tunnel_url ne répond pas encore depuis ce poste (DNS local ?)." >&2
fi

share_url="$tunnel_url/$DEMO_SUFFIX"
make_qr "$share_url"

cat >"$PAGE_FILE" <<HTML
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>Séance publique : essayer l'outil</title>
<style>
  body { margin: 0; min-height: 100vh; display: flex; flex-direction: column;
         align-items: center; justify-content: center; gap: 1.5rem;
         font-family: system-ui, sans-serif; background: #fff; color: #1a1a1a; }
  h1 { margin: 0; font-size: 2.2rem; }
  svg { width: min(65vh, 80vw); height: auto; }
  p { margin: 0; font-size: 1.3rem; font-family: ui-monospace, monospace; }
</style>
</head>
<body>
<h1>Séance publique : essayez depuis votre tablette</h1>
$(sed '/^<?xml/d' "$QR_FILE")
<p>$share_url</p>
</body>
</html>
HTML

if command -v wslview >/dev/null; then
    wslview "$CODE_MAP_URL"
    wslview "$(wslpath -w "$PAGE_FILE")"
elif command -v xdg-open >/dev/null; then
    xdg-open "$CODE_MAP_URL"
    xdg-open "$PAGE_FILE"
fi

echo
echo "Lien public : $share_url"
echo "QR code     : $PAGE_FILE"
echo "Carte du code : $CODE_MAP_URL"
echo "Ctrl+C pour fermer le tunnel (le conteneur continue : make docker-stop)."
wait "$tunnel_pid"
