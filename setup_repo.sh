#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# Push JARVIS al repo GitHub — VIMU DEVS
# ─────────────────────────────────────────────────────────────
set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_DIR"

echo "📁 Directorio: $REPO_DIR"
echo "📋 Archivos a subir:"
ls -la

# Inicializar git si no existe
if [ ! -d .git ]; then
    echo "🔧 Inicializando git..."
    git init
    git config user.name "Vilu - VIMU DEVS"
    git config user.email "matias.villegas.m@vimudevs.com"
    git add .
    git commit -m "🎙️ VIMU JARVIS - Initial commit

- jarvis_clap.py: Clap detection + TTS + music playback
- README.md: Documentación completa
- voice: es-ES-AlvaroNeural (español neutro)"
else
    echo "✅ Git ya inicializado"
    git status
fi

# Agregar remote (reemplaza TOKEN con tu GitHub PAT)
# Genera uno en: https://github.com/settings/tokens
# Scope: repo (Full repository)
GITHUB_TOKEN="TU_TOKEN_AQUI"
REPO_URL="https://github.com/vimudevsbot/vimu-jarvis.git"

echo ""
echo "⚠️  Reemplaza TU_TOKEN_AQUI en la línea abajo con tu GitHub PAT"
echo "   o ejecuta manualmente:"
echo ""
echo "   git remote add origin https://TU_TOKEN@github.com/vimudevsbot/vimu-jarvis.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "📝 Para crear un TOKEN nuevo:"
echo "   https://github.com/settings/tokens → Generate new token (classic)"
echo "   Scopes: repo ✓"
