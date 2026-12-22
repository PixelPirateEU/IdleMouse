import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

import "idletime"

PlasmoidItem {
    id: root

    // Always transparent desktop widget with no background frame
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    // Helpful wide default canvas so the mouse can stroll across the desktop
    implicitWidth: 680
    implicitHeight: 240
    Layout.minimumWidth: 160
    Layout.minimumHeight: 140
    Layout.preferredWidth: 680
    Layout.preferredHeight: 240

    readonly property bool inEditMode: Boolean(
        Plasmoid.containment &&
        Plasmoid.containment.corona &&
        Plasmoid.containment.corona.editMode
    )

    readonly property bool previewMode: Boolean(Plasmoid.configuration.previewMode)
    readonly property string activeMouseStyle: (Plasmoid.configuration.mouseStyle === "storybook" || Plasmoid.configuration.mouseStyle === "bluey")
        ? Plasmoid.configuration.mouseStyle
        : "holo"
    readonly property bool shouldShowMouse: idleMonitor.idle || previewMode

    function nextMouseStyle(cur) {
        if (cur === "holo") return "bluey"
        if (cur === "bluey") return "storybook"
        return "holo"
    }

    function styleDisplayName(styleId) {
        if (styleId === "bluey") return i18n("Bluey-Maus")
        if (styleId === "holo") return i18n("HoloHUD-Hologramm-Maus")
        return i18n("Bilderbuch-Maus")
    }

    // Quick contextual actions via right-click on the widget
    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: root.previewMode ? i18n("Vorschau-Modus beenden") : i18n("Vorschau-Modus aktivieren")
            icon.name: root.previewMode ? "view-hidden" : "view-visible"
            onTriggered: Plasmoid.configuration.previewMode = !root.previewMode
        },
        PlasmaCore.Action {
            text: i18n("Maus-Stil wechseln → %1", root.styleDisplayName(root.nextMouseStyle(root.activeMouseStyle)))
            icon.name: "preferences-desktop-theme"
            onTriggered: Plasmoid.configuration.mouseStyle = root.nextMouseStyle(root.activeMouseStyle)
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Käse-Pause")
            icon.name: "food-symbolic"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("cheese")
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Lauschen")
            icon.name: "audio-volume-low"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("listen")
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Laufen")
            icon.name: "go-next"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("walk")
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Tanzen")
            icon.name: "audio-x-generic"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("dance")
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Freudig springen")
            icon.name: "go-up"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("jump")
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Teleportieren")
            icon.name: "transform-move"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("teleport")
            }
        },
        PlasmaCore.Action {
            text: i18n("Zufällige Extra-Szene testen")
            icon.name: "games-highscores"
            visible: root.activeMouseStyle !== "storybook"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerRandomExtraScene()
            }
        },
        PlasmaCore.Action {
            text: i18n("Szene testen: Einnicken")
            icon.name: "system-suspend"
            onTriggered: {
                Plasmoid.configuration.previewMode = true
                behavior.triggerTestScene("sleep")
            }
        }
    ]

    IdleMonitor {
        id: idleMonitor
        enabled: true
        timeoutSeconds: Math.max(5, Plasmoid.configuration.idleTimeoutSeconds)

        onResumedFromIdle: {
            if (!root.previewMode) {
                behavior.handleUserReturned()
            }
        }
    }

    Connections {
        target: Plasmoid.configuration
        function onTestSceneNonceChanged() {
            const req = Plasmoid.configuration.testSceneRequest
            if (req && req.length > 0) {
                behavior.triggerTestScene(req)
            }
        }
    }

    fullRepresentation: Item {
        id: stage
        anchors.fill: parent
        clip: true

        // Subtle helper outline visible ONLY while Plasma Desktop Edit Mode is active
        Rectangle {
            id: editModeGuide
            anchors.fill: parent
            anchors.margins: 4
            radius: 14
            visible: root.inEditMode
            color: Qt.rgba(0.15, 0.14, 0.12, 0.22)
            border.color: Qt.rgba(0.95, 0.89, 0.78, 0.75)
            border.width: 2

            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 8
                width: Math.min(parent.height * 0.78, 170)
                height: width
                source: Qt.resolvedUrl("assets/sprites/" + root.activeMouseStyle + "/idle_open.png")
                fillMode: Image.PreserveAspectFit
                opacity: behavior.mouseVisible ? 0.0 : 0.45
                smooth: true
                mipmap: true
            }

            Rectangle {
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.margins: 10
                radius: 8
                color: Qt.rgba(0.12, 0.11, 0.10, 0.72)
                implicitWidth: guideLabel.implicitWidth + 16
                implicitHeight: guideLabel.implicitHeight + 8

                Text {
                    id: guideLabel
                    anchors.centerIn: parent
                    color: "#f8f3ea"
                    font.pixelSize: 12
                    text: i18n("IdleMouse – Laufbereich (erscheint nach %1 s Leerlauf)", Plasmoid.configuration.idleTimeoutSeconds)
                }
            }
        }

        BehaviorController {
            id: behavior
            anchors.fill: parent
            stageWidth: stage.width
            stageHeight: stage.height
            configuredMouseSize: Plasmoid.configuration.mouseSize
            mouseStyle: root.activeMouseStyle
            shouldShow: root.shouldShowMouse
            idleElapsedSeconds: idleMonitor.idleElapsedSeconds
            enableCheese: Plasmoid.configuration.enableCheeseScene
            enableGroom: Plasmoid.configuration.enableGroomScene
            enableSleep: Plasmoid.configuration.enableSleepScene
            enableDance: Plasmoid.configuration.enableDanceScene
            enableJump: Plasmoid.configuration.enableJumpScene
            enableTeleport: Plasmoid.configuration.enableTeleportScene
            enableHacker: Plasmoid.configuration.enableHackerScene
            enableChase: Plasmoid.configuration.enableChaseScene
            enableKnock: Plasmoid.configuration.enableKnockScene
            enableRoll: Plasmoid.configuration.enableRollScene
            enableBubbles: Plasmoid.configuration.enableBubblesScene
            enableCoffee: Plasmoid.configuration.enableCoffeeScene
            enableJetpack: Plasmoid.configuration.enableJetpackScene
            enableJuggle: Plasmoid.configuration.enableJuggleScene
            enableStartleExit: Plasmoid.configuration.enableStartleExit
        }

        MouseActor {
            id: mouseActor
            visible: behavior.mouseVisible
            opacity: behavior.actorOpacity
            x: behavior.actorX
            y: behavior.actorY
            width: behavior.effectiveMouseSize
            height: behavior.effectiveMouseSize
            spriteName: behavior.currentSprite
            scene: behavior.currentScene
            facingRight: behavior.facingRight
            mouseStyle: root.activeMouseStyle
            hopOffset: behavior.hopOffset
            rollAngle: behavior.rollAngle
            coffeeJitterX: behavior.coffeeJitterX
            teleportScaleX: behavior.teleportScaleX
            teleportScaleY: behavior.teleportScaleY
            teleportOpacity: behavior.teleportOpacity
        }

        ParticleOverlay {
            id: particles
            anchors.fill: parent
            active: behavior.mouseVisible && behavior.actorOpacity > 0.2
            mouseStyle: root.activeMouseStyle
            currentScene: behavior.currentScene
            actorX: behavior.actorX
            actorY: behavior.actorY
            actorSize: behavior.effectiveMouseSize
            teleportBeamX: behavior.teleportBeamX
            facingRight: behavior.facingRight
        }

        ExtraSceneOverlay {
            id: extraOverlay
            anchors.fill: parent
            active: behavior.mouseVisible && behavior.actorOpacity > 0.2
            mouseStyle: root.activeMouseStyle
            currentScene: behavior.currentScene
            actorX: behavior.actorX
            actorY: behavior.actorY
            actorSize: behavior.effectiveMouseSize
            facingRight: behavior.facingRight
            chaseTargetX: behavior.chaseTargetX
            chaseTargetY: behavior.chaseTargetY
            knockPulse: behavior.knockPulse
        }
    }
}
