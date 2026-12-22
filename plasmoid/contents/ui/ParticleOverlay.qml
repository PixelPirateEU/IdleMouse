import QtQuick

Item {
    id: overlay

    property string currentScene: "idle"
    property string mouseStyle: "holo"
    property real actorX: 0
    property real actorY: 0
    property real actorSize: 180
    property real teleportBeamX: 0
    property bool facingRight: true
    property bool active: false

    readonly property bool isHolo: mouseStyle === "holo"
    readonly property bool isTeleporting: currentScene === "teleport_out" || currentScene === "teleport_in"

    clip: false

    // --- Floating "z / Z" sleep bubbles ---
    Item {
        id: zzzGroup
        visible: overlay.active && overlay.currentScene === "sleep"
        x: overlay.actorX + overlay.actorSize * (overlay.facingRight ? 0.62 : 0.24)
        y: overlay.actorY + overlay.actorSize * 0.22
        width: 60
        height: 80

        Repeater {
            model: 3
            delegate: Text {
                id: zLabel
                required property int index
                text: index === 0 ? "z" : (index === 1 ? "Z" : "z")
                font.family: "Serif"
                font.italic: true
                font.bold: true
                font.pixelSize: Math.max(12, overlay.actorSize * (0.08 + index * 0.025))
                color: overlay.isHolo ? "#00f0ff" : "#f4ede1"
                style: Text.Outline
                styleColor: overlay.isHolo ? "#071426" : "#6e5a47"
                opacity: 0

                property real drift: 0
                x: index * 10 + Math.sin(drift * Math.PI * 2 + index) * 7
                y: 45 - drift * 55

                SequentialAnimation on drift {
                    running: zzzGroup.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: zLabel.index * 750 }
                    ParallelAnimation {
                        NumberAnimation {
                            target: zLabel
                            property: "drift"
                            from: 0.0
                            to: 1.0
                            duration: 2250
                            easing.type: Easing.OutQuad
                        }
                        SequentialAnimation {
                            NumberAnimation {
                                target: zLabel
                                property: "opacity"
                                from: 0.0
                                to: 0.92
                                duration: 450
                            }
                            PauseAnimation { duration: 1100 }
                            NumberAnimation {
                                target: zLabel
                                property: "opacity"
                                to: 0.0
                                duration: 700
                            }
                        }
                    }
                }
            }
        }
    }

    // --- Cheese crumbs drifting down while nibbling ---
    Item {
        id: crumbGroup
        visible: overlay.active && overlay.currentScene === "cheese"
        x: overlay.actorX + overlay.actorSize * (overlay.facingRight ? 0.54 : 0.34)
        y: overlay.actorY + overlay.actorSize * 0.56
        width: 44
        height: 54

        Repeater {
            model: 4
            delegate: Rectangle {
                id: crumb
                required property int index
                width: Math.max(3, overlay.actorSize * 0.022)
                height: width * 0.8
                radius: width * 0.35
                color: overlay.isHolo ? (index % 2 === 0 ? "#ffb000" : "#ffdf6e") : (index % 2 === 0 ? "#f6c94c" : "#e5a933")
                border.color: overlay.isHolo ? "#00f0ff" : "#8a6220"
                border.width: 0.6
                opacity: 0

                property real progress: 0
                x: 12 + (index - 1.5) * 8 + progress * ((index % 2 === 0 ? 1 : -1) * 10)
                y: progress * 34
                rotation: progress * 160 * (index % 2 === 0 ? 1 : -1)

                SequentialAnimation {
                    running: crumbGroup.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: crumb.index * 420 }
                    ParallelAnimation {
                        NumberAnimation {
                            target: crumb
                            property: "progress"
                            from: 0.0
                            to: 1.0
                            duration: 950
                            easing.type: Easing.InQuad
                        }
                        SequentialAnimation {
                            NumberAnimation {
                                target: crumb
                                property: "opacity"
                                from: 0.0
                                to: 0.95
                                duration: 140
                            }
                            PauseAnimation { duration: 480 }
                            NumberAnimation {
                                target: crumb
                                property: "opacity"
                                to: 0.0
                                duration: 330
                            }
                        }
                    }
                    PauseAnimation { duration: 600 }
                }
            }
        }
    }

    // --- Soft dust puffs behind paws while walking, scurrying, or leaping ---
    Item {
        id: dustGroup
        visible: overlay.active && (overlay.currentScene === "walk" || overlay.currentScene === "scurry" || overlay.currentScene === "jump")
        x: overlay.actorX + overlay.actorSize * (overlay.facingRight ? 0.16 : 0.72)
        y: overlay.actorY + overlay.actorSize * 0.78
        width: 40
        height: 28

        Repeater {
            model: 3
            delegate: Rectangle {
                id: puff
                required property int index
                property real life: 0
                width: Math.max(6, overlay.actorSize * (0.045 + life * 0.04))
                height: width
                radius: width / 2
                color: overlay.isHolo ? "#00f0ff" : "#dfd4c3"
                opacity: 0

                x: (overlay.facingRight ? -1 : 1) * life * (18 + index * 6) + 12
                y: 12 - life * (10 + index * 4)

                SequentialAnimation {
                    running: dustGroup.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: puff.index * (overlay.currentScene === "scurry" ? 90 : 240) }
                    ParallelAnimation {
                        NumberAnimation {
                            target: puff
                            property: "life"
                            from: 0.0
                            to: 1.0
                            duration: overlay.currentScene === "scurry" ? 280 : 620
                            easing.type: Easing.OutQuad
                        }
                        SequentialAnimation {
                            NumberAnimation {
                                target: puff
                                property: "opacity"
                                from: 0.0
                                to: overlay.currentScene === "scurry" ? 0.65 : 0.42
                                duration: 90
                            }
                            NumberAnimation {
                                target: puff
                                property: "opacity"
                                to: 0.0
                                duration: overlay.currentScene === "scurry" ? 190 : 530
                            }
                        }
                    }
                }
            }
        }
    }

    // --- Cute startled exclamation mark ("!") ---
    Text {
        id: startleMark
        visible: overlay.active && overlay.currentScene === "startle"
        text: "!"
        font.family: "Serif"
        font.bold: true
        font.pixelSize: Math.max(20, overlay.actorSize * 0.17)
        color: overlay.isHolo ? "#ff3366" : "#ffde7a"
        style: Text.Outline
        styleColor: overlay.isHolo ? "#3a0818" : "#7a3b20"

        x: overlay.actorX + overlay.actorSize * (overlay.facingRight ? 0.56 : 0.36)
        y: overlay.actorY + overlay.actorSize * 0.02

        scale: visible ? 1.0 : 0.3
        Behavior on scale {
            NumberAnimation { duration: 150; easing.type: Easing.OutBack }
        }
    }

    // --- Floating musical notes while dancing across the screen ---
    Item {
        id: musicGroup
        visible: overlay.active && overlay.currentScene === "dance"
        x: overlay.actorX + overlay.actorSize * 0.12
        y: overlay.actorY + overlay.actorSize * 0.04
        width: overlay.actorSize * 0.76
        height: overlay.actorSize * 0.55

        Repeater {
            model: 4
            delegate: Text {
                id: noteLabel
                required property int index
                readonly property var glyphs: ["♪", "♫", "♪", "♬"]
                readonly property var colors: overlay.isHolo
                    ? ["#00f0ff", "#00ff9c", "#9e7bff", "#ffb000"]
                    : ["#ffd34e", "#ff8fab", "#88d4ff", "#a7f08b"]
                text: glyphs[index]
                font.bold: true
                font.pixelSize: Math.max(15, overlay.actorSize * (0.11 + (index % 2) * 0.03))
                color: colors[index]
                style: Text.Outline
                styleColor: overlay.isHolo ? "#041020" : "#2f3a56"
                opacity: 0

                property real t: 0
                x: (index * 0.26) * musicGroup.width + Math.sin(t * Math.PI * 3 + index) * 11
                y: musicGroup.height * 0.72 - t * 62
                rotation: Math.sin(t * Math.PI * 2 + index) * 16

                SequentialAnimation {
                    running: musicGroup.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: noteLabel.index * 360 }
                    ParallelAnimation {
                        NumberAnimation {
                            target: noteLabel
                            property: "t"
                            from: 0.0
                            to: 1.0
                            duration: 1450
                            easing.type: Easing.OutQuad
                        }
                        SequentialAnimation {
                            NumberAnimation {
                                target: noteLabel
                                property: "opacity"
                                from: 0.0
                                to: 0.96
                                duration: 220
                            }
                            PauseAnimation { duration: 760 }
                            NumberAnimation {
                                target: noteLabel
                                property: "opacity"
                                to: 0.0
                                duration: 470
                            }
                        }
                    }
                }
            }
        }
    }

    // --- Joyful twinkling sparkles while leaping across the screen ---
    Item {
        id: jumpSparkleGroup
        visible: overlay.active && overlay.currentScene === "jump"
        x: overlay.actorX + overlay.actorSize * 0.06
        y: overlay.actorY + overlay.actorSize * 0.02
        width: overlay.actorSize * 0.88
        height: overlay.actorSize * 0.72

        Repeater {
            model: 4
            delegate: Text {
                id: starLabel
                required property int index
                text: index % 2 === 0 ? "✦" : "★"
                font.pixelSize: Math.max(12, overlay.actorSize * (0.08 + (index % 2) * 0.025))
                color: overlay.isHolo
                    ? (index % 2 === 0 ? "#00f0ff" : "#00ff9c")
                    : (index % 2 === 0 ? "#ffe066" : "#fff4cc")
                style: Text.Outline
                styleColor: overlay.isHolo ? "#071426" : "#7a5520"
                opacity: 0

                property real p: 0
                x: (0.12 + index * 0.24) * jumpSparkleGroup.width + (overlay.facingRight ? -1 : 1) * p * 18
                y: (0.30 + (index % 2) * 0.22) * jumpSparkleGroup.height - p * 26
                scale: 0.5 + Math.sin(p * Math.PI) * 0.7

                SequentialAnimation {
                    running: jumpSparkleGroup.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: starLabel.index * 190 }
                    ParallelAnimation {
                        NumberAnimation {
                            target: starLabel
                            property: "p"
                            from: 0.0
                            to: 1.0
                            duration: 720
                            easing.type: Easing.OutQuad
                        }
                        SequentialAnimation {
                            NumberAnimation {
                                target: starLabel
                                property: "opacity"
                                from: 0.0
                                to: 0.95
                                duration: 140
                            }
                            NumberAnimation {
                                target: starLabel
                                property: "opacity"
                                to: 0.0
                                duration: 580
                            }
                        }
                    }
                }
            }
        }
    }

    // --- Transporter beam, energy rings & sparks during teleport_out / teleport_in ---
    Item {
        id: teleportFx
        visible: overlay.active && overlay.isTeleporting
        x: overlay.teleportBeamX
        y: overlay.actorY
        width: overlay.actorSize
        height: overlay.actorSize

        // Luminous vertical transporter light column
        Rectangle {
            id: beamColumn
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.04
            width: parent.width * 0.56
            height: parent.height * 0.92
            radius: width / 2
            opacity: 0.46
            gradient: Gradient {
                GradientStop { position: 0.0; color: "transparent" }
                GradientStop { position: 0.25; color: overlay.isHolo ? "#6600f0ff" : "#667ce8ff" }
                GradientStop { position: 0.65; color: overlay.isHolo ? "#aa00ff9c" : "#99ffe066" }
                GradientStop { position: 1.0; color: "transparent" }
            }

            SequentialAnimation on width {
                running: teleportFx.visible
                loops: Animation.Infinite
                NumberAnimation { to: teleportFx.width * 0.68; duration: 140; easing.type: Easing.InOutSine }
                NumberAnimation { to: teleportFx.width * 0.28; duration: 140; easing.type: Easing.InOutSine }
            }
        }

        // Bright thin core laser beam
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.06
            width: Math.max(4, parent.width * 0.06)
            height: parent.height * 0.88
            radius: width / 2
            color: overlay.isHolo ? "#e0faff" : "#ffffff"
            opacity: 0.82
        }

        // Rising / descending holographic transporter rings
        Repeater {
            model: 3
            delegate: Rectangle {
                id: ring
                required property int index
                property real phase: 0
                anchors.horizontalCenter: parent.horizontalCenter
                width: teleportFx.width * (0.34 + Math.sin(phase * Math.PI) * 0.36)
                height: Math.max(8, teleportFx.height * 0.09)
                radius: height / 2
                color: "transparent"
                border.color: overlay.isHolo
                    ? (index % 2 === 0 ? "#00f0ff" : "#00ff9c")
                    : (index % 2 === 0 ? "#7ce8ff" : "#ffe066")
                border.width: 2.5
                opacity: Math.sin(phase * Math.PI) * 0.95
                y: overlay.currentScene === "teleport_out"
                    ? teleportFx.height * (0.86 - phase * 0.78)
                    : teleportFx.height * (0.08 + phase * 0.78)

                SequentialAnimation on phase {
                    running: teleportFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: ring.index * 110 }
                    NumberAnimation { from: 0.0; to: 1.0; duration: 330; easing.type: Easing.InOutQuad }
                }
            }
        }

        // Energy particle bursts around the transporter column
        Repeater {
            model: 6
            delegate: Text {
                id: warpSpark
                required property int index
                property real life: 0
                text: overlay.isHolo ? (index % 2 === 0 ? "◆" : "✦") : "✦"
                font.pixelSize: Math.max(10, overlay.actorSize * 0.075)
                color: overlay.isHolo
                    ? (index % 3 === 0 ? "#00f0ff" : (index % 3 === 1 ? "#00ff9c" : "#9e7bff"))
                    : (index % 2 === 0 ? "#ffe066" : "#88e8ff")
                opacity: Math.sin(life * Math.PI) * 0.96
                x: teleportFx.width * (0.20 + (index * 0.12)) + Math.sin(life * Math.PI * 2 + index) * 14
                y: teleportFx.height * (0.85 - life * 0.75)

                SequentialAnimation on life {
                    running: teleportFx.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: warpSpark.index * 55 }
                    NumberAnimation { from: 0.0; to: 1.0; duration: 310; easing.type: Easing.OutQuad }
                }
            }
        }
    }

    // --- Subtle listening ripples near ears while listening ---
    Item {
        id: listenCue
        visible: overlay.active && overlay.currentScene === "listen"
        x: overlay.actorX + overlay.actorSize * (overlay.facingRight ? 0.66 : 0.16)
        y: overlay.actorY + overlay.actorSize * 0.10
        width: 34
        height: 34

        Repeater {
            model: 2
            delegate: Text {
                id: arcText
                required property int index
                text: overlay.facingRight ? ")" : "("
                font.bold: true
                font.pixelSize: Math.max(13, overlay.actorSize * (0.09 + index * 0.03))
                color: overlay.isHolo ? "#00ff9c" : "#f4ede1"
                style: Text.Outline
                styleColor: overlay.isHolo ? "#071426" : "#7b6550"
                opacity: 0
                x: overlay.facingRight ? index * 7 : (1 - index) * 7
                y: 6 - index * 2

                SequentialAnimation on opacity {
                    running: listenCue.visible
                    loops: Animation.Infinite
                    PauseAnimation { duration: arcText.index * 320 }
                    NumberAnimation { from: 0.0; to: 0.78; duration: 350 }
                    NumberAnimation { to: 0.0; duration: 650 }
                    PauseAnimation { duration: 700 }
                }
            }
        }
    }
}
