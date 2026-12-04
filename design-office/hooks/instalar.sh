#!/usr/bin/env bash
# Activa los hooks de Git del proyecto en este clon (no toca otros repositorios).
set -e
cd "$(dirname "$0")/../.."
git config core.hooksPath design-office/hooks/git
chmod +x design-office/hooks/git/* design-office/hooks/*.sh
echo "Hooks de Git activos: $(git config core.hooksPath)"
