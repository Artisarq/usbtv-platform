#!/usr/bin/env bash
# Auditoria Avoid AI Design de archivos de interfaz. Uso: auditar-frontend.sh <origen> <archivo>...
#   origen: claude-code | git-pre-commit | ci | manual (queda en el registro)
# Ejecuta el escaner oficial del repositorio (scripts/detect.mjs de funboy322/avoid-ai-design, sin dependencias),
# anota el resultado en design-office/audits/registro.jsonl y sale con 2 si hay hallazgos P0 o P1.
set -uo pipefail
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
ORIGEN="${1:-manual}"; shift || true
DETECT="$RAIZ/.claude/skills/avoid-ai-design/scripts/detect.mjs"
REG="$RAIZ/design-office/audits/registro.jsonl"
archivos=()
for f in "$@"; do
  case "$f" in
    */node_modules/*|*/tests/*|*/usbtv/*|*/examples/*|*/proposals/*) continue ;;
    *.html|*.css|*.js|*.jsx|*.tsx|*.svg) [ -f "$f" ] && archivos+=("$f") ;;
  esac
done
[ ${#archivos[@]} -eq 0 ] && exit 0
command -v node >/dev/null || { echo "auditar-frontend: falta Node 18+ para detect.mjs" >&2; exit 0; }
salida=$(node "$DETECT" --json "${archivos[@]}" 2>&1); codigo=$?
resumen=$(printf '%s' "$salida" | node -e '
let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{const j=JSON.parse(s);
process.stdout.write(JSON.stringify({totales:j.summary,hallazgos:(j.findings||[]).map(x=>x.severity+" "+x.id+" "+x.file+":"+(x.lines||[]).join(",")).slice(0,40)}))}
catch(e){process.stdout.write(JSON.stringify({error:"salida no JSON",texto:s.slice(0,300)}))}})')
mkdir -p "$(dirname "$REG")"
printf '{"fecha":"%s","origen":"%s","archivos":%s,"codigo":%s,"resultado":%s}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$ORIGEN" \
  "$(printf '%s\n' "${archivos[@]}" | sed "s#^$RAIZ/##" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>process.stdout.write(JSON.stringify(s.trim().split("\n"))))')" \
  "$codigo" "$resumen" >> "$REG"
if [ "$codigo" -eq 2 ]; then
  echo "Avoid AI Design: hallazgos P0/P1. Corrige o justifica con 'avoid-ai-design-ignore: <ID>' (registro: design-office/audits/registro.jsonl)" >&2
  node "$DETECT" "${archivos[@]}" >&2
  exit 2
fi
exit 0
