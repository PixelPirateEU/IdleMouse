#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Baue natives Wayland-Idle-Plugin (KF6::IdleTime)..."
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)"

echo "==> Führe Unit-Tests aus..."
ctest --test-dir build --output-on-failure

PLASMOID_ID="org.idlemouse.widget"
echo "==> Installiere KDE Plasma 6 Widget ($PLASMOID_ID)..."
if kpackagetool6 --type Plasma/Applet --list 2>/dev/null | grep -qx "$PLASMOID_ID"; then
    kpackagetool6 --type Plasma/Applet --upgrade "$SCRIPT_DIR/plasmoid"
else
    kpackagetool6 --type Plasma/Applet --install "$SCRIPT_DIR/plasmoid"
fi

echo ""
echo "Fertig! IdleMouse wurde benutzerlokal installiert."
echo "Hinzufügen: Rechtsklick auf den Desktop -> Bearbeitungsmodus starten -> Miniprogramme hinzufügen -> \"IdleMouse\""
echo "Hinweis: Falls ein Update eingespielt wurde, Plasma ggf. neu laden mit: systemctl --user restart plasma-plasmashell.service"
