import QtQuick

Item {
    id: extraFx

    property string currentScene: "idle"
    property string mouseStyle: "holo"
    property real actorX: 0
    property real actorY: 0
    property real actorSize: 180
    property bool facingRight: true
    property bool active: false

    // Live choreography feeds from BehaviorController
    property real chaseTargetX: 200
    property real chaseTargetY: 40
    property int knockPulse: 0

    readonly property bool isHolo: mouseStyle === "holo"

    // =========================================================================
    // 1. HACKER: Rising Matrix / CachyOS code glyphs (0, 1, </>, {})
    // =========================================================================
    Item {
        id: hackerFx
        visible: extraFx.active && extraFx.currentScene === "hacker"
        x: extraFx.actorX + extraFx.actorSize * (extraFx.facingRight ? 0.44 : 0.04)
        y: extraFx.actorY + extraFx.actorSize * 0.04
        width: extraFx.actorSize * 0.56
        height: extraFx.actorSize * 0.62

        Repeater {
            model: 6
            delegate: Text {
                id: codeGlyph
                required property int index
                readonly property var tokens: ["0", "1", "</>", "01", "{ }", ">>"]
                text: tokens[index]
                font.family: "Monospace"
                font.bold: true
                font.pixelSize: Math.max(11, extraFx.actorSize * 0.075)
                color: extraFx.isHolo
                    ? (index % 2 === 0 ? "#00ff9c" : "#00f0ff")
                    : (index % 2 === 0 ? "#48d88a" : "#6ec6ff")
                style: Text.Outline
                styleColor: "#041220"
                opacity: 0

                property real p: 0
                x: (index * 0.17) * hackerFx.width + Math.sin(p * Math.PI * 2 + index) * 6
                y: hackerFx.height * 0.88 - p * (hackerFx.height * 0.92)

                SequentialAnimation {
                    running: hackerFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: codeGlyph.index * 230 }
                    ParallelAnimation {
                        NumberAnimation { target: codeGlyph; property: "p"; from: 0.0; to: 1.0; duration: 1200; easing.type: Easing.OutQuad }
                        SequentialAnimation {
                            NumberAnimation { target: codeGlyph; property: "opacity"; from: 0.0; to: 0.95; duration: 180 }
                            PauseAnimation { duration: 640 }
                            NumberAnimation { target: codeGlyph; property: "opacity"; to: 0.0; duration: 380 }
                        }
                    }
                }
            }
        }
    }

    // =========================================================================
    // 2. CHASE: Fluttering Butterfly (Bluey) or Hovering Holo-Drone (HoloHUD)
    // =========================================================================
    Item {
        id: chaseTarget
        visible: extraFx.active && extraFx.currentScene === "chase"
        x: extraFx.chaseTargetX - width / 2
        y: extraFx.chaseTargetY - height / 2
        width: Math.max(30, extraFx.actorSize * 0.24)
        height: width

        property real flutter: 0
        SequentialAnimation on flutter {
            running: chaseTarget.visible
            loops: Animation.Infinite
            NumberAnimation { to: 1.0; duration: 140; easing.type: Easing.InOutSine }
            NumberAnimation { to: 0.0; duration: 140; easing.type: Easing.InOutSine }
        }

        // Bluey pastel butterfly
        Item {
            anchors.fill: parent
            visible: !extraFx.isHolo

            Rectangle {
                width: parent.width * 0.48
                height: parent.height * (0.42 + chaseTarget.flutter * 0.26)
                radius: width * 0.5
                anchors.right: parent.horizontalCenter
                anchors.verticalCenter: parent.verticalCenter
                color: "#ff9eb5"
                border.color: "#2f3a56"
                border.width: 2
                rotation: -18 - chaseTarget.flutter * 18
            }
            Rectangle {
                width: parent.width * 0.48
                height: parent.height * (0.42 + chaseTarget.flutter * 0.26)
                radius: width * 0.5
                anchors.left: parent.horizontalCenter
                anchors.verticalCenter: parent.verticalCenter
                color: "#ffd34e"
                border.color: "#2f3a56"
                border.width: 2
                rotation: 18 + chaseTarget.flutter * 18
            }
            Rectangle {
                width: Math.max(4, parent.width * 0.14)
                height: parent.height * 0.56
                radius: width / 2
                anchors.centerIn: parent
                color: "#2f3a56"
            }
        }

        // HoloHUD mini hovering cyber-drone with glowing emerald rotor ring!
        Item {
            anchors.fill: parent
            visible: extraFx.isHolo

            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                y: parent.height * 0.16
                width: parent.width * (0.82 + chaseTarget.flutter * 0.18)
                height: Math.max(4, parent.height * 0.16)
                radius: height / 2
                color: "#4400ff9c"
                border.color: "#00ff9c"
                border.width: 1.8
            }
            Rectangle {
                anchors.centerIn: parent
                width: parent.width * 0.46
                height: width
                radius: width / 2
                color: "#55092947"
                border.color: "#00f0ff"
                border.width: 2.2
                Rectangle {
                    anchors.centerIn: parent
                    width: parent.width * 0.42
                    height: width
                    radius: width / 2
                    color: "#ffb000"
                }
            }
        }
    }

    // =========================================================================
    // 3. KNOCK: Expanding glass-knock / HUD touch ripple rings
    // =========================================================================
    Item {
        id: knockFx
        visible: extraFx.active && extraFx.currentScene === "knock"
        x: extraFx.actorX + extraFx.actorSize * (extraFx.facingRight ? 0.50 : 0.22)
        y: extraFx.actorY + extraFx.actorSize * 0.44
        width: extraFx.actorSize * 0.34
        height: width

        property real ringPhase: 0

        Connections {
            target: extraFx
            function onKnockPulseChanged() {
                if (knockFx.visible) {
                    knockRingAnim.restart()
                }
            }
        }

        NumberAnimation {
            id: knockRingAnim
            target: knockFx
            property: "ringPhase"
            from: 0.0
            to: 1.0
            duration: 420
            easing.type: Easing.OutCubic
        }

        Repeater {
            model: 2
            delegate: Rectangle {
                required property int index
                anchors.centerIn: parent
                property real localP: Math.max(0, Math.min(1, knockFx.ringPhase * 1.25 - index * 0.22))
                width: knockFx.width * (0.28 + localP * 0.85)
                height: width
                radius: width / 2
                color: "transparent"
                border.color: extraFx.isHolo ? "#00ff9c" : "#ffe066"
                border.width: 2.5
                opacity: Math.sin(localP * Math.PI) * 0.92
            }
        }
    }

    // =========================================================================
    // 4. ROLL DIZZY: Orbiting stars above head after 360° somersault
    // =========================================================================
    Item {
        id: dizzyFx
        visible: extraFx.active && extraFx.currentScene === "roll_dizzy"
        x: extraFx.actorX + extraFx.actorSize * 0.14
        y: extraFx.actorY + extraFx.actorSize * 0.02
        width: extraFx.actorSize * 0.72
        height: extraFx.actorSize * 0.24

        property real orbit: 0
        NumberAnimation on orbit {
            running: dizzyFx.visible
            from: 0
            to: Math.PI * 2
            duration: 1200
            loops: Animation.Infinite
        }

        Repeater {
            model: 3
            delegate: Text {
                required property int index
                property real angle: dizzyFx.orbit + index * (Math.PI * 2 / 3)
                text: index % 2 === 0 ? "★" : "✦"
                font.pixelSize: Math.max(13, extraFx.actorSize * 0.095)
                color: extraFx.isHolo
                    ? (index === 0 ? "#00f0ff" : (index === 1 ? "#ffb000" : "#00ff9c"))
                    : (index === 0 ? "#ffd34e" : "#fff1a8")
                style: Text.Outline
                styleColor: extraFx.isHolo ? "#041020" : "#5a4218"
                x: dizzyFx.width * 0.46 + Math.cos(angle) * (dizzyFx.width * 0.36)
                y: dizzyFx.height * 0.40 + Math.sin(angle) * (dizzyFx.height * 0.28)
                scale: 0.75 + (Math.sin(angle) + 1.0) * 0.22
            }
        }
    }

    // =========================================================================
    // 5. BUBBLES: Rising shimmering soap bubbles / Holo energy orbs with pop
    // =========================================================================
    Item {
        id: bubblesFx
        visible: extraFx.active && (extraFx.currentScene === "bubbles" || extraFx.currentScene === "bubbles_watch")
        x: extraFx.actorX + extraFx.actorSize * (extraFx.facingRight ? 0.56 : -0.18)
        y: extraFx.actorY - extraFx.actorSize * 0.12
        width: extraFx.actorSize * 0.62
        height: extraFx.actorSize * 0.82

        Repeater {
            model: 5
            delegate: Item {
                id: bubbleOrb
                required property int index
                property real life: 0
                property real sz: Math.max(12, extraFx.actorSize * (0.08 + (index % 3) * 0.032))
                width: sz
                height: sz
                x: bubblesFx.width * (extraFx.facingRight ? 0.16 : 0.76)
                   + (extraFx.facingRight ? 1 : -1) * life * (24 + index * 10)
                   + Math.sin(life * Math.PI * 3 + index) * 10
                y: bubblesFx.height * 0.78 - life * (bubblesFx.height * 0.84)
                opacity: 0

                Rectangle {
                    anchors.fill: parent
                    radius: width / 2
                    color: extraFx.isHolo
                        ? (bubbleOrb.index % 2 === 0 ? "#3800f0ff" : "#389e7bff")
                        : (bubbleOrb.index % 2 === 0 ? "#55bfeaff" : "#55ffd1e8")
                    border.color: extraFx.isHolo
                        ? (bubbleOrb.index % 2 === 0 ? "#00f0ff" : "#9e7bff")
                        : "#ffffff"
                    border.width: 1.8

                    Rectangle {
                        width: parent.width * 0.28
                        height: width * 0.7
                        radius: width / 2
                        x: parent.width * 0.2
                        y: parent.height * 0.18
                        color: "#ddffffff"
                    }
                }

                SequentialAnimation {
                    running: bubblesFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: bubbleOrb.index * 360 }
                    ParallelAnimation {
                        NumberAnimation { target: bubbleOrb; property: "life"; from: 0.0; to: 1.0; duration: 1900; easing.type: Easing.OutSine }
                        SequentialAnimation {
                            NumberAnimation { target: bubbleOrb; property: "opacity"; from: 0.0; to: 0.94; duration: 240 }
                            PauseAnimation { duration: 1380 }
                            NumberAnimation { target: bubbleOrb; property: "opacity"; to: 0.0; duration: 280 }
                        }
                    }
                }
            }
        }
    }

    // =========================================================================
    // 6. COFFEE: Cozy rising steam curls -> Caffeine energy sparks!
    // =========================================================================
    Item {
        id: coffeeSteamFx
        visible: extraFx.active && extraFx.currentScene === "coffee"
        x: extraFx.actorX + extraFx.actorSize * (extraFx.facingRight ? 0.56 : 0.26)
        y: extraFx.actorY + extraFx.actorSize * 0.34
        width: 38
        height: 48

        Repeater {
            model: 3
            delegate: Text {
                id: steamWisp
                required property int index
                text: "~"
                rotation: 90
                font.bold: true
                font.pixelSize: Math.max(14, extraFx.actorSize * 0.095)
                color: extraFx.isHolo ? "#ffb000" : "#f5ece0"
                opacity: 0
                property real s: 0
                x: 6 + index * 10 + Math.sin(s * Math.PI * 2 + index) * 4
                y: 36 - s * 34

                SequentialAnimation {
                    running: coffeeSteamFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: steamWisp.index * 380 }
                    ParallelAnimation {
                        NumberAnimation { target: steamWisp; property: "s"; from: 0.0; to: 1.0; duration: 1200 }
                        SequentialAnimation {
                            NumberAnimation { target: steamWisp; property: "opacity"; from: 0.0; to: 0.82; duration: 280 }
                            NumberAnimation { target: steamWisp; property: "opacity"; to: 0.0; duration: 920 }
                        }
                    }
                }
            }
        }
    }

    Item {
        id: coffeeBuzzFx
        visible: extraFx.active && extraFx.currentScene === "coffee_buzz"
        x: extraFx.actorX + extraFx.actorSize * 0.05
        y: extraFx.actorY + extraFx.actorSize * 0.04
        width: extraFx.actorSize * 0.90
        height: extraFx.actorSize * 0.55

        Repeater {
            model: 4
            delegate: Text {
                id: bolt
                required property int index
                text: "⚡"
                font.pixelSize: Math.max(13, extraFx.actorSize * 0.095)
                color: extraFx.isHolo ? (index % 2 === 0 ? "#00ff9c" : "#ffb000") : "#ffd34e"
                x: (index < 2 ? 0.08 : 0.78) * coffeeBuzzFx.width
                y: (index % 2 === 0 ? 0.12 : 0.54) * coffeeBuzzFx.height
                opacity: 0

                SequentialAnimation on opacity {
                    running: coffeeBuzzFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: bolt.index * 110 }
                    NumberAnimation { from: 0.0; to: 1.0; duration: 120 }
                    NumberAnimation { to: 0.0; duration: 180 }
                }
            }
        }
    }

    // =========================================================================
    // 7. JETPACK: Glowing Fire (Bluey) or Cyan-Plasma (HoloHUD) exhaust trail
    // =========================================================================
    Item {
        id: jetpackFx
        visible: extraFx.active && extraFx.currentScene === "jetpack"
        x: extraFx.actorX + extraFx.actorSize * (extraFx.facingRight ? -0.14 : 0.78)
        y: extraFx.actorY + extraFx.actorSize * 0.42
        width: extraFx.actorSize * 0.38
        height: extraFx.actorSize * 0.42

        Repeater {
            model: 5
            delegate: Rectangle {
                id: exhaust
                required property int index
                property real t: 0
                width: Math.max(7, extraFx.actorSize * (0.095 - t * 0.055))
                height: width
                radius: width / 2
                color: extraFx.isHolo
                    ? (index % 2 === 0 ? "#00f0ff" : "#00ff9c")
                    : (index % 2 === 0 ? "#ff8c2b" : "#ffd34e")
                opacity: (1.0 - t) * 0.88
                x: (extraFx.facingRight ? 0.85 : 0.15) * jetpackFx.width
                   + (extraFx.facingRight ? -1 : 1) * t * (extraFx.actorSize * 0.46)
                y: jetpackFx.height * 0.25 + t * (extraFx.actorSize * 0.18) + (index - 2) * 3

                SequentialAnimation on t {
                    running: jetpackFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: exhaust.index * 75 }
                    NumberAnimation { from: 0.0; to: 1.0; duration: 360; easing.type: Easing.OutQuad }
                }
            }
        }
    }

    // =========================================================================
    // 8. JUGGLE: True 3-ball sinusoidal juggling (Mini Cheese / Holo Orbs!)
    // =========================================================================
    Item {
        id: juggleFx
        visible: extraFx.active && extraFx.currentScene === "juggle"
        x: extraFx.actorX + extraFx.actorSize * 0.06
        y: extraFx.actorY - extraFx.actorSize * 0.18
        width: extraFx.actorSize * 0.88
        height: extraFx.actorSize * 0.72

        property real phase: 0
        NumberAnimation on phase {
            running: juggleFx.visible
            from: 0
            to: Math.PI * 2
            duration: 1440
            loops: Animation.Infinite
        }

        Repeater {
            model: 3
            delegate: Item {
                required property int index
                property real a: juggleFx.phase + index * (Math.PI * 2 / 3)
                width: Math.max(14, extraFx.actorSize * 0.11)
                height: width
                x: juggleFx.width * 0.44 + Math.cos(a) * (juggleFx.width * 0.38)
                y: juggleFx.height * 0.62 - Math.abs(Math.sin(a)) * (juggleFx.height * 0.56)
                rotation: (a * 180 / Math.PI) * 0.6

                // Mini golden Swiss cheese cube (Bluey)
                Rectangle {
                    anchors.fill: parent
                    visible: !extraFx.isHolo
                    radius: 3
                    color: "#ffd34e"
                    border.color: "#2f3a56"
                    border.width: 2
                    Rectangle {
                        width: parent.width * 0.28
                        height: width
                        radius: width / 2
                        x: parent.width * 0.22
                        y: parent.height * 0.22
                        color: "#d49020"
                    }
                    Rectangle {
                        width: parent.width * 0.22
                        height: width
                        radius: width / 2
                        x: parent.width * 0.58
                        y: parent.height * 0.55
                        color: "#d49020"
                    }
                }

                // Glowing HoloHUD energy orb (Gold / Cyan / Emerald)
                Rectangle {
                    anchors.fill: parent
                    visible: extraFx.isHolo
                    radius: width / 2
                    color: index === 0 ? "#66ffb000" : (index === 1 ? "#6600f0ff" : "#6600ff9c")
                    border.color: index === 0 ? "#ffb000" : (index === 1 ? "#00f0ff" : "#00ff9c")
                    border.width: 2.2
                    Rectangle {
                        anchors.centerIn: parent
                        width: parent.width * 0.4
                        height: width
                        radius: width / 2
                        color: "#e0faff"
                    }
                }
            }
        }
    }
}
