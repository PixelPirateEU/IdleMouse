# IdleMouse – KDE Plasma 6 Desktop-Widget

Ein transparentes KDE-Plasma-6-Desktop-Widget für **CachyOS (Wayland & X11)**: Sobald dein PC im Leerlauf ist (Standard: **60 Sekunden** ohne Maus- oder Tastatureingaben), erscheint eine süße Maus im weichen Bilderbuch-Stil und vertreibt sich die Zeit auf deinem Desktop.

## Funktionen

- **Komplett transparenter Hintergrund (`NoBackground`)**: Solange du aktiv arbeitest, ist das Widget unsichtbar.
- **Native Wayland-Idle-Erkennung (`KF6::IdleTime`)**: Nutzt `ext-idle-notify-v1` ohne Polling und ohne Root-Rechte.
- **Lebendige Bilderbuch-Szenen**:
  - Blinzeln (inkl. gelegentlichem Doppelblinzeln) & sanftes Atmen
  - Mit der Nase am Boden schnuppern
  - Ein Stück über die transparente Widget-Fläche hin- und herlaufen (mit kleinen Staubwölkchen)
  - Auf den Hinterpfoten aufrichten und mit den Ohren lauschen, ob du zurückkommst
  - **Käse-Pause**: Holt ein Stück Löcherkäse hervor und knabbert genüsslich (mit kleinen Krümeln)
  - **Putzen**: Streicht sich niedlich mit den Pfötchen über Schnauze und Ohren
  - **Tanzen**: Tanzt fröhlich mit schwebenden Musiknoten (`♪`, `♫`) quer über den Bildschirm
  - **Freudig springen**: Hüpft in großen, fröhlichen Bögen mit Funkel-Sternchen über den Bildschirm
  - **Teleportieren**: Löst sich in einem leuchtenden Beam-Lichtstrahl mit Energie-Ringen auf und materialisiert sich an einer anderen Bildschirmposition
  - **8 Extra-Szenen (exklusiv für HoloHUD & Bluey)**:
    - **Hacker-Maus**: Tippt hektisch auf einem Mini-Laptop / schwebenden Holo-Terminal mit aufsteigendem Code (`0`, `1`, `</>`)
    - **Jagen**: Verfolgt einen flatternden Schmetterling bzw. eine kleine Holo-Drohne quer über den Bildschirm
    - **Ans Glas klopfen & winken**: Klopft neugierig gegen die Scheibe (mit Touch-Ringen) und winkt freundlich
    - **Stolpern & Purzelbaum**: Rollt eine volle 360°-Drehung übers Widget und landet mit kreisenden Schwindel-Sternchen
    - **Seifenblasen pusten**: Pustet schillernde Seifenblasen / Holo-Energiekugeln in die Luft
    - **Kaffee-Pause**: Schlürft heißen Kaffee und bekommt danach einen kurzen Koffein-Schub mit riesigen wachen Augen
    - **Jetpack-Flug**: Saust mit Mini-Jetpack / Holo-Booster im hohen Bogen durch die Luft
    - **Käse-Jonglage**: Jongliert stolz 3 kleine Käsewürfel / leuchtende Holo-Orbs
  - **Müde werden & Einnicken**: Gähnt nach längerem Leerlauf und döst mit schwebenden „Zzz“-Blasen ein
  - **Rückkehr-Reaktion**: Zuckt bei der ersten Maus- oder Tastatureingabe kurz erschrocken zusammen (`!`) und huscht blitzschnell weg
- **Drei wählbare Maus-Stile**:
  - **Hologramm-Maus (HoloHUD-Design – Standard)**: Passend zum HoloHUD-Theme mit halbtransparentem Cyan-Glas (`#00F0FF`), Hex-Mesh, Scanlines, Projektor-Ring, Gold-Daten-Käse (`#FFB000`), Live-Hologramm-Flimmern und Rot-Alarm-Glitch (`#FF3366`) beim Erschrecken
  - **Cartoon-Maus (Bluey-Stil)**: Extra lustige 2D-Cartoon-Maus mit überzeichneten Ausdrücken (riesiger Käse & Hamsterbacken, Pfote hinterm Riesen-Ohr, Schlaf-Nasenblase, Cartoon-Schreck-Sprung)
  - **Bilderbuch-Maus**: Weicher, liebevoller Aquarell-/Buntstift-Stil
- **Konfigurierbar**: Maus-Stil, Leerlaufzeit (5–3600 s), Mausgröße, einzelne Szenen ein-/ausschaltbar sowie ein Vorschau- & Testmodus.

## Voraussetzungen (CachyOS / Arch Linux)

In einer Standard-CachyOS-KDE-Plasma-6-Installation bereits enthalten:
- `cmake`, `gcc` (oder `clang`)
- `qt6-base`, `qt6-declarative`
- `kidletime` (KF6)
- `kpackagetool6` (Teil von `kpackage` / Plasma 6)

## Installation (ohne `sudo`)

```bash
chmod +x install.sh uninstall.sh
./install.sh
```

Danach auf dem KDE-Desktop:
1. Rechtsklick auf den Desktop → **Bearbeitungsmodus starten**
2. **Miniprogramme hinzufügen** → nach **IdleMouse** suchen
3. Widget auf den Desktop ziehen (z. B. breit am unteren Bildschirmrand — im Bearbeitungsmodus zeigt ein dezenter Rahmen den Laufbereich an)
4. Bearbeitungsmodus beenden

## Testen & Entwickeln

- **Direktes Vorschaufenster ohne Desktop-Änderung:**
  ```bash
  plasmoidviewer -a ./plasmoid
  ```
- **Unit-Tests für die Idle-Erkennung:**
  ```bash
  cmake -B build -S . && cmake --build build -j && ctest --test-dir build --output-on-failure
  ```
- **Deinstallation:**
  ```bash
  ./uninstall.sh
  ```
