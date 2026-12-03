#!/usr/bin/env bash
# Copy built theme files into each app's config location.
set -euo pipefail
cd "$(dirname "$0")"
NAME=$(python3 -c 'import tomllib;print(tomllib.load(open("palette.toml","rb"))["name"])')
SLUG=${NAME,,}
B=build

# KDE Plasma colour scheme
mkdir -p ~/.local/share/color-schemes
cp "$B/kde/$NAME.colors" ~/.local/share/color-schemes/
command -v plasma-apply-colorscheme >/dev/null && plasma-apply-colorscheme "$NAME" || true

# Konsole (select it in Settings > Edit Current Profile > Appearance)
mkdir -p ~/.local/share/konsole
cp "$B/konsole/$NAME.colorscheme" ~/.local/share/konsole/

# VS Code (then: Ctrl+K Ctrl+T > pick the theme; reload window if missing)
VS=~/.vscode/extensions/local.$SLUG-theme-0.1.0
rm -rf "$VS"; mkdir -p "$VS"
cp -r "$B/vscode/." "$VS/"

# Vim (add `colorscheme $SLUG` to ~/.vimrc)
mkdir -p ~/.vim/colors
cp "$B/vim/$SLUG.vim" ~/.vim/colors/

echo "Installed $NAME."
