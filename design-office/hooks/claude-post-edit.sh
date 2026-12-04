#!/usr/bin/env bash
# Hook PostToolUse de Claude Code (.claude/settings.json): recibe el JSON del evento por stdin, toma el archivo
# editado y, si es de interfaz, corre la auditoria. Salida 2 = Claude Code muestra el informe a Claude para corregir.
set -uo pipefail
f=$(node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{const j=JSON.parse(s);process.stdout.write((j.tool_input&&(j.tool_input.file_path||j.tool_input.path))||"")}catch(e){}})')
[ -n "$f" ] || exit 0
exec bash "$(dirname "$0")/auditar-frontend.sh" claude-code "$f"
