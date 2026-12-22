# IdleMouse – KDE Plasma 6 Desktop-Widget

![Vorschau der drei IdleMouse-Stile: HoloHUD Hologramm, Bluey Cartoon & Bilderbuch](docs/preview.png)

Ein transparentes KDE-Plasma-6-Desktop-Widget für **CachyOS (Wayland & X11)**: Sobald dein PC im Leerlauf ist (Standard: **60 Sekunden** ohne Maus- oder Tastatureingaben), erscheint eine animierte Maus auf deinem Desktop und vertreibt sich mit vielen witzigen Szenen die Zeit — bis du Maus oder Tastatur wieder bewegst.

Standardmäßig startet das Widget mit der **Hologramm-Maus im HoloHUD-Design**; in den Einstellungen oder per Rechtsklick kannst du jederzeit zwischen **drei liebevoll gestalteten Maus-Stilen** wechseln.

---

## Maus-Stile

| Stil | Beschreibung | Sprites | Extra-Szenen |
|---|---|---:|:---:|
| **Hologramm-Maus (`holo`, Standard)** | Abgestimmt auf das **HoloHUD**-Desktop-Design: halbtransparenter Cyan-Glas-Körper (`#00F0FF` / `#38B6FF`), Hex-Mesh, Scanlines, Projektor-Ring, Live-Flimmern & Scanline-Sweep, Gold-Daten-Käse (`#FFB000`) und Rot-Alarm-Glitch (`#FF3366`) beim Erschrecken | 38 | Ja |
| **Cartoon-Maus im Bluey-Stil (`bluey`)** | Extra lustiger, abgerundeter 2D-Pastell-Cartoon-Stil mit riesigen ausdrucksstarken Augen, schwebenden Augenbrauen und überzeichneten Posen (riesiger Käse & Hamsterbacken, Pfote hinterm Riesen-Ohr, Schlaf-Nasenblase, Cartoon-Schreck-Sprung) | 38 | Ja |
| **Bilderbuch-Maus (`storybook`)** | Weicher, klassischer Aquarell-/Buntstift-Illustrationsstil für einen ruhigen, gemütlichen Desktop-Begleiter | 22 | Klassisch ruhig |

---

## Funktionen & Szenen

- **Komplett transparenter Hintergrund (`NoBackground`)**: Solange du aktiv arbeitest, ist das Widget vollständig unsichtbar.
- **Native Wayland-Idle-Erkennung (`KF6::IdleTime`)**: Nutzt `ext-idle-notify-v1` per Push-Benachrichtigung — kein CPU-Polling, sofortige Reaktion auf Eingaben und komplett ohne Root-Rechte (`sudo`).
- **Hilfe im Plasma-Bearbeitungsmodus**: Im Desktop-Bearbeitungsmodus erscheint ein dezenter Rahmen mit Vorschau-Silhouette, damit du das transparente Widget bequem verschieben und verbreitern kannst.

### Basis-Szenen (alle 3 Maus-Stile)
- **Sitzen & Blinzeln**: Sanftes Atmen, Blinzeln und gelegentliches Doppelblinzeln
- **Schnuppern**: Beugt sich neugierig nach vorn und schnuppert am Boden (im HoloHUD-Stil mit smaragdgrünem Boden-Scanner)
- **Laufen**: Spaziert quer über die transparente Widget-Fläche hin und her (mit kleinen Staubwölkchen)
- **Aufrichten & Lauschen**: Richtet sich auf und horcht aufmerksam, ob du bald zurückkommst (im HoloHUD-Stil mit Radarwellen)
- **Käse-Pause**: Holt ein Stück Löcherkäse (bzw. goldenen Daten-Käse) hervor und knabbert genüsslich mit fallenden Krümeln
- **Putzen**: Streicht sich niedlich mit den Pfötchen über Schnauze und Ohren
- **Tanzen**: Tanzt fröhlich mit schwebenden Musiknoten (`♪`, `♫`, `♬`) quer über den Bildschirm
- **Freudig springen**: Hüpft in großen Parabel-Bögen mit Funkel-Sternchen (`✦`, `★`) über das Widget
- **Teleportieren**: Löst sich in einem leuchtenden Transporter-Lichtstrahl mit Energie-Ringen auf und materialisiert sich an einer anderen Position (gelegentlich als Doppel-Teleport)
- **Müde werden & Einnicken**: Gähnt nach längerem Leerlauf (> 2 Min.) und döst mit schwebenden „Zzz“-Blasen (und Schlaf-Nasenblase bei Holo/Bluey) ein
- **Rückkehr-Reaktion**: Zuckt bei der ersten Maus- oder Tastatureingabe kurz erschrocken zusammen (`!`) und huscht blitzschnell weg

### 8 Extra-Szenen (exklusiv für HoloHUD & Bluey)
- **Hacker-Maus**: Tippt hektisch auf einem Mini-Laptop / schwebenden Holo-Terminal, während Code-Zeichen (`0`, `1`, `</>`) aufsteigen
- **Jagen**: Verfolgt einen flatternden Schmetterling bzw. eine kleine Holo-Drohne quer über den Bildschirm
- **Ans Glas klopfen & winken**: Klopft neugierig von innen gegen den Bildschirm (mit Touch-/Klopf-Ringen) und winkt freundlich
- **Stolpern & Purzelbaum**: Rollt eine volle 360°-Drehung über das Widget und grinst verlegen mit kreisenden Schwindel-Sternchen
- **Seifenblasen pusten**: Pustet schillernde Seifenblasen bzw. leuchtende Holo-Energiekugeln in die Luft
- **Kaffee-Pause**: Schlürft heißen Kaffee mit Dampfwölkchen und bekommt danach einen kurzen Koffein-Schub mit riesigen wachen Augen
- **Jetpack-Flug**: Saust mit Mini-Jetpack / Holo-Plasma-Booster im hohen Bogen über den Bildschirm
- **Käse-Jonglage**: Jongliert stolz 3 kleine Käsewürfel bzw. leuchtende Holo-Orbs über ihrem Kopf

---

## Einstellungen & Bedienung

Über **Rechtsklick auf das Widget → IdleMouse einrichten** kannst du alles anpassen:
- **Maus-Stil** (inkl. Live-Vorschau im Einstellungsdialog)
- **Leerlaufzeit** bis zum Erscheinen (`5–3600` Sekunden, Standard: `60 s`)
- **Mausgröße** (`80–360 px`)
- **Einzelne Szenen ein-/ausschalten** (Basis-Szenen sowie die 8 Extra-Szenen für HoloHUD & Bluey)
- **Vorschau- & Testmodus**: Zeigt die Maus sofort ohne Wartezeit an und bietet Schnelltest-Buttons für jede einzelne Szene

Zusätzlich stehen per **Rechtsklick auf das Widget** direkte Schnellaktionen bereit (Vorschau-Modus umschalten, Maus-Stil durchwechseln, Szenen & zufällige Extra-Szene sofort testen).

---

## Voraussetzungen (CachyOS / Arch Linux)

In einer Standard-CachyOS-KDE-Plasma-6-Installation bereits enthalten:
- `cmake`, `gcc` (oder `clang`)
- `qt6-base`, `qt6-declarative`
- `kidletime` (KF6)
- `kpackagetool6` (Teil von `kpackage` / Plasma 6)
- *(Optional für die Sprite-Generatoren)*: `python`, `python-cairo`, `imagemagick`

---

## Installation & Aktualisierung (ohne `sudo`)

```bash
git clone https://github.com/PixelPirateEU/IdleMouse.git
cd IdleMouse
./install.sh
```

`install.sh` kompiliert das native `KF6::IdleTime`-QML-Plugin, führt die Unit-Tests aus und installiert bzw. aktualisiert das Widget benutzerlokal unter `~/.local/share/plasma/plasmoids/org.idlemouse.widget/`.

### Auf dem KDE-Desktop hinzufügen
1. Rechtsklick auf den Desktop → **Bearbeitungsmodus starten**
2. **Miniprogramme hinzufügen** → nach **IdleMouse** suchen
3. Widget auf den Desktop ziehen (z. B. breit am unteren Bildschirmrand)
4. Bearbeitungsmodus beenden

> **Hinweis nach einem Update (`git pull && ./install.sh`):** Falls das Widget bereits auf dem Desktop aktiv ist, lädt Plasma die neuen QML-/Sprite-Dateien nach einem kurzen Neustart der Shell neu:
> ```bash
> systemctl --user restart plasma-plasmashell.service
> ```

### Deinstallation
```bash
./uninstall.sh
```

---

## Projektstruktur & Entwicklung

```text
IdleMouse/
├── CMakeLists.txt                       # CMake-Build für das KF6::IdleTime-QML-Plugin & Tests
├── install.sh / uninstall.sh            # Benutzerlokale Installation & Entfernung via kpackagetool6
├── plugin/                              # Natives Wayland-Idle-QML-Plugin (IdleMonitor)
├── tests/                               # QtTest-Unit-Tests (tst_idlemonitor)
├── scripts/
│   ├── generate_holo_sprites.py         # PyCairo-Generator für die 38 HoloHUD-Hologramm-Sprites
│   ├── generate_bluey_sprites.py        # PyCairo-Generator für die 38 Bluey-Cartoon-Sprites
│   └── process_sprites.py               # Freistellung & Grundlinien-Ausrichtung der Bilderbuch-Sprites
└── plasmoid/
    ├── metadata.json                    # Plasma-6-Applet-Metadaten (org.idlemouse.widget)
    └── contents/
        ├── config/                      # KConfigXT-Schema (main.xml) & Konfigurationsseiten
        └── ui/
            ├── main.qml                 # Transparentes PlasmoidItem, IdleMonitor & Kontextmenü
            ├── BehaviorController.qml   # Verhaltens-Zustandsautomat & alle Szenen-Choreografien
            ├── MouseActor.qml           # Flackerfreie Sprite-Darstellung & Live-Hologramm-Effekte
            ├── ParticleOverlay.qml      # Partikel-Effekte für Basis-Szenen & Teleport-Beam
            ├── ExtraSceneOverlay.qml    # Vordergrund-Animationen der 8 Extra-Szenen
            ├── ConfigGeneral.qml        # Kirigami-Einstellungsdialog mit Live-Vorschau
            └── assets/sprites/          # Transparente 512x512-Sprites (holo/, bluey/, storybook/)
```

### Testen & Entwickeln
- **Direktes Vorschaufenster ohne Desktop-Änderung:**
  ```bash
  plasmoidviewer -a ./plasmoid
  ```
- **Build & Unit-Tests für die Idle-Erkennung:**
  ```bash
  cmake -B build -S . && cmake --build build -j && ctest --test-dir build --output-on-failure
  ```
- **Vektor-Sprites neu erzeugen:**
  ```bash
  python3 scripts/generate_holo_sprites.py plasmoid/contents/ui/assets/sprites/holo
  python3 scripts/generate_bluey_sprites.py plasmoid/contents/ui/assets/sprites/bluey
  ```
