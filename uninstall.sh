#!/usr/bin/env bash
set -euo pipefail

PLASMOID_ID="org.idlemouse.widget"
echo "==> Entferne KDE Plasma 6 Widget ($PLASMOID_ID)..."
kpackagetool6 --type Plasma/Applet --remove "$PLASMOID_ID"
echo "IdleMouse wurde entfernt."
