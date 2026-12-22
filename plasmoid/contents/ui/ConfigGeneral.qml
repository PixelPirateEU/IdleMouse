import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    id: configPage

    property alias cfg_idleTimeoutSeconds: timeoutSpin.value
    property alias cfg_mouseSize: sizeSlider.value
    property string cfg_mouseStyle: "holo"
    property alias cfg_enableCheeseScene: cheeseCheck.checked
    property alias cfg_enableGroomScene: groomCheck.checked
    property alias cfg_enableSleepScene: sleepCheck.checked
    property alias cfg_enableDanceScene: danceCheck.checked
    property alias cfg_enableJumpScene: jumpCheck.checked
    property alias cfg_enableTeleportScene: teleportCheck.checked
    property alias cfg_enableHackerScene: hackerCheck.checked
    property alias cfg_enableChaseScene: chaseCheck.checked
    property alias cfg_enableKnockScene: knockCheck.checked
    property alias cfg_enableRollScene: rollCheck.checked
    property alias cfg_enableBubblesScene: bubblesCheck.checked
    property alias cfg_enableCoffeeScene: coffeeCheck.checked
    property alias cfg_enableJetpackScene: jetpackCheck.checked
    property alias cfg_enableJuggleScene: juggleCheck.checked
    property alias cfg_enableStartleExit: startleCheck.checked
    property alias cfg_previewMode: previewSwitch.checked
    property string cfg_testSceneRequest: ""
    property int cfg_testSceneNonce: 0

    property string previewSpriteName: "idle_open"
    readonly property bool styleSupportsExtraScenes: cfg_mouseStyle === "holo" || cfg_mouseStyle === "bluey"

    readonly property var stylePresets: [
        { id: "holo",      label: i18n("Hologramm-Maus (HoloHUD-Design – Standard)") },
        { id: "bluey",     label: i18n("Cartoon-Maus im Bluey-Stil (Extra lustig)") },
        { id: "storybook", label: i18n("Bilderbuch-Maus (Weich & süß)") }
    ]

    function styleIndexForId(styleId) {
        for (let i = 0; i < stylePresets.length; ++i) {
            if (stylePresets[i].id === styleId) {
                return i
            }
        }
        return 0
    }

    function spriteForPreviewScene(sceneKey) {
        switch (sceneKey) {
        case "blink": return "idle_blink"
        case "sniff": return "sniff_1"
        case "walk": return "walk_1"
        case "listen": return "listen_1"
        case "cheese": return "cheese_2"
        case "groom": return "groom_2"
        case "sleep": return "sleep_2"
        case "dance": return "dance_1"
        case "jump": return "jump_2"
        case "teleport": return "listen_1"
        case "hacker": return "hacker_1"
        case "chase": return "chase_2"
        case "knock": return "knock_2"
        case "roll": return "roll_2"
        case "bubbles": return "bubbles_1"
        case "coffee": return "coffee_2"
        case "jetpack": return "jetpack_2"
        case "juggle": return "juggle_1"
        case "startle": return "startle"
        default: return "idle_open"
        }
    }

    function requestSceneTest(sceneKey) {
        previewSpriteName = spriteForPreviewScene(sceneKey)
        previewSwitch.checked = true
        cfg_testSceneRequest = sceneKey
        cfg_testSceneNonce = cfg_testSceneNonce + 1
    }

    Kirigami.FormLayout {
        anchors.left: parent.left
        anchors.right: parent.right

        // --- Live mini preview of the storybook mouse ---
        Item {
            Kirigami.FormData.label: i18n("Vorschau:")
            implicitWidth: 160
            implicitHeight: 136

            Rectangle {
                anchors.fill: parent
                radius: 10
                color: configPage.cfg_mouseStyle === "holo" ? "#051428" : Qt.rgba(0.16, 0.18, 0.22, 0.14)
                border.color: configPage.cfg_mouseStyle === "holo" ? "#00f0ff" : Kirigami.Theme.disabledTextColor
                border.width: configPage.cfg_mouseStyle === "holo" ? 1.5 : 1

                MouseActor {
                    anchors.centerIn: parent
                    width: Math.min(126, Math.max(68, sizeSlider.value * 0.56))
                    height: width
                    spriteName: configPage.previewSpriteName
                    scene: "idle"
                    facingRight: true
                    mouseStyle: configPage.cfg_mouseStyle
                }
            }
        }

        // --- Mouse character style ---
        QQC2.ComboBox {
            id: styleCombo
            Kirigami.FormData.label: i18n("Maus-Stil:")
            Layout.preferredWidth: 280
            model: configPage.stylePresets
            textRole: "label"
            currentIndex: configPage.styleIndexForId(configPage.cfg_mouseStyle)
            onActivated: function(index) {
                configPage.cfg_mouseStyle = configPage.stylePresets[index].id
            }
        }

        // --- Idle timing ---
        QQC2.SpinBox {
            id: timeoutSpin
            Kirigami.FormData.label: i18n("Leerlaufzeit bis zum Erscheinen:")
            from: 5
            to: 3600
            stepSize: 5
            editable: true
            textFromValue: function(value) { return i18n("%1 Sekunden", value) }
            valueFromText: function(text) { return parseInt(text, 10) || 60 }
        }

        // --- Mouse size ---
        RowLayout {
            Kirigami.FormData.label: i18n("Mausgröße:")
            spacing: Kirigami.Units.smallSpacing

            QQC2.Slider {
                id: sizeSlider
                from: 80
                to: 360
                stepSize: 10
                Layout.preferredWidth: 180
            }

            QQC2.Label {
                text: Math.round(sizeSlider.value) + " px"
                Layout.minimumWidth: 48
            }
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Szenen & Verhalten")
        }

        QQC2.CheckBox {
            id: cheeseCheck
            text: i18n("Käse-Pause (knabbert an einem Stück Käse)")
        }

        QQC2.CheckBox {
            id: groomCheck
            text: i18n("Putzen (streicht mit den Pfötchen über Schnauze & Ohren)")
        }

        QQC2.CheckBox {
            id: sleepCheck
            text: i18n("Müde werden & Einnicken (Gähnen + „Zzz“ nach längerem Leerlauf)")
        }

        QQC2.CheckBox {
            id: danceCheck
            text: i18n("Tanzen (tanzt fröhlich mit Musiknoten über den Bildschirm)")
        }

        QQC2.CheckBox {
            id: jumpCheck
            text: i18n("Freudig springen (hüpft in großen Bögen über den Bildschirm)")
        }

        QQC2.CheckBox {
            id: teleportCheck
            text: i18n("Teleportieren (beamt sich im Lichtstrahl an eine andere Position)")
        }

        QQC2.CheckBox {
            id: startleCheck
            text: i18n("Rückkehr-Reaktion (kurz erschrecken und blitzschnell weghuschen)")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Extra-Szenen (nur HoloHUD & Bluey)")
        }

        QQC2.Label {
            visible: !configPage.styleSupportsExtraScenes
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            opacity: 0.72
            text: i18n("Die folgenden Extra-Szenen sind exklusiv für die HoloHUD-Hologramm-Maus und die Bluey-Cartoon-Maus verfügbar (die Bilderbuch-Maus bleibt klassisch ruhig).")
        }

        QQC2.CheckBox {
            id: hackerCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Hacker-Maus (tippt hektisch am Mini-Laptop / Holo-Terminal)")
        }

        QQC2.CheckBox {
            id: chaseCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Jagen (verfolgt einen Schmetterling bzw. eine Holo-Drohne)")
        }

        QQC2.CheckBox {
            id: knockCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Ans Glas klopfen & winken (klopft von innen an den Bildschirm)")
        }

        QQC2.CheckBox {
            id: rollCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Stolpern & Purzelbaum (360°-Rolle mit Schwindel-Sternchen)")
        }

        QQC2.CheckBox {
            id: bubblesCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Seifenblasen pusten (schillernde Blasen / Holo-Energiekugeln)")
        }

        QQC2.CheckBox {
            id: coffeeCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Kaffee-Pause (schlürft heißen Kaffee + Koffein-Schub)")
        }

        QQC2.CheckBox {
            id: jetpackCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Jetpack-Flug (saust mit Mini-Jetpack / Holo-Booster durch die Luft)")
        }

        QQC2.CheckBox {
            id: juggleCheck
            enabled: configPage.styleSupportsExtraScenes
            text: i18n("Käse-Jonglage (jongliert 3 Käsewürfel / Holo-Orbs)")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Vorschau- & Testmodus")
        }

        QQC2.Switch {
            id: previewSwitch
            Kirigami.FormData.label: i18n("Sofort anzeigen:")
            text: i18n("Vorschau-Modus (ohne 60 s Wartezeit)")
        }

        Flow {
            Kirigami.FormData.label: i18n("Szene auslösen:")
            Layout.fillWidth: true
            spacing: 6

            QQC2.Button { text: i18n("Blinzeln");   onClicked: configPage.requestSceneTest("blink") }
            QQC2.Button { text: i18n("Schnuppern"); onClicked: configPage.requestSceneTest("sniff") }
            QQC2.Button { text: i18n("Laufen");     onClicked: configPage.requestSceneTest("walk") }
            QQC2.Button { text: i18n("Lauschen");   onClicked: configPage.requestSceneTest("listen") }
            QQC2.Button { text: i18n("Käse");       onClicked: configPage.requestSceneTest("cheese") }
            QQC2.Button { text: i18n("Putzen");     onClicked: configPage.requestSceneTest("groom") }
            QQC2.Button { text: i18n("Tanzen");     onClicked: configPage.requestSceneTest("dance") }
            QQC2.Button { text: i18n("Springen");   onClicked: configPage.requestSceneTest("jump") }
            QQC2.Button { text: i18n("Teleport");   onClicked: configPage.requestSceneTest("teleport") }
            QQC2.Button { text: i18n("Schlafen");   onClicked: configPage.requestSceneTest("sleep") }
            QQC2.Button { text: i18n("Erschrecken"); onClicked: configPage.requestSceneTest("startle") }
            QQC2.Button { text: i18n("Hacker");     enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("hacker") }
            QQC2.Button { text: i18n("Jagen");      enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("chase") }
            QQC2.Button { text: i18n("Klopfen");    enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("knock") }
            QQC2.Button { text: i18n("Purzelbaum"); enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("roll") }
            QQC2.Button { text: i18n("Blasen");     enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("bubbles") }
            QQC2.Button { text: i18n("Kaffee");     enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("coffee") }
            QQC2.Button { text: i18n("Jetpack");    enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("jetpack") }
            QQC2.Button { text: i18n("Jonglieren"); enabled: configPage.styleSupportsExtraScenes; onClicked: configPage.requestSceneTest("juggle") }
        }

        QQC2.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            opacity: 0.72
            text: i18n("Tipp: Nach Klick auf eine Test-Szene unten auf „Anwenden“ klicken – oder direkt per Rechtsklick auf das Widget Szenen testen.")
        }
    }
}
