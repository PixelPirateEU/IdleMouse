import QtQuick

Item {
    id: actor

    property string spriteName: "idle_open"
    property string scene: "idle"
    property bool facingRight: true
    property string mouseStyle: "holo"
    property real hopOffset: 0
    property real rollAngle: 0.0
    property real coffeeJitterX: 0.0
    property real teleportScaleX: 1.0
    property real teleportScaleY: 1.0
    property real teleportOpacity: 1.0

    readonly property string spriteFolder: mouseStyle === "storybook" ? "storybook" : (mouseStyle === "bluey" ? "bluey" : "holo")
    readonly property bool isHoloStyle: mouseStyle === "holo"
    readonly property bool isCartoonStyle: mouseStyle === "bluey" || mouseStyle === "holo"

    readonly property var baseSpriteKeys: [
        "idle_open", "idle_blink",
        "sniff_1", "sniff_2",
        "walk_1", "walk_2", "walk_3", "walk_4",
        "listen_1", "listen_2",
        "cheese_1", "cheese_2",
        "groom_1", "groom_2",
        "yawn", "sleep_1", "sleep_2",
        "dance_1", "dance_2",
        "jump_1", "jump_2",
        "startle"
    ]

    readonly property var extraFunSpriteKeys: [
        "hacker_1", "hacker_2",
        "chase_1", "chase_2",
        "knock_1", "knock_2",
        "roll_1", "roll_2",
        "bubbles_1", "bubbles_2",
        "coffee_1", "coffee_2",
        "jetpack_1", "jetpack_2",
        "juggle_1", "juggle_2"
    ]

    readonly property var activeSpriteKeys: isCartoonStyle
        ? baseSpriteKeys.concat(extraFunSpriteKeys)
        : baseSpriteKeys

    readonly property string resolvedSpriteName: {
        if (!isCartoonStyle && extraFunSpriteKeys.indexOf(spriteName) !== -1) {
            return "idle_open"
        }
        return spriteName
    }

    // Subtle secondary motion properties
    property real breathScale: 1.0
    property real bodyTilt: 0.0
    property real walkBob: 0.0
    property real holoPulseOpacity: 1.0

    // Live holographic energy hum & occasional subtle glitch flicker
    SequentialAnimation on holoPulseOpacity {
        running: actor.visible && actor.isHoloStyle
        loops: Animation.Infinite
        NumberAnimation { to: 0.91; duration: 1350; easing.type: Easing.InOutSine }
        NumberAnimation { to: 1.0; duration: 1350; easing.type: Easing.InOutSine }
        NumberAnimation { to: 0.93; duration: 1100; easing.type: Easing.InOutSine }
        NumberAnimation { to: 0.72; duration: 45 }
        NumberAnimation { to: 1.0; duration: 65 }
    }

    onIsHoloStyleChanged: {
        if (!isHoloStyle) {
            holoPulseOpacity = 1.0
        }
    }

    SequentialAnimation on breathScale {
        running: actor.visible && (actor.scene === "idle" || actor.scene === "sleep" || actor.scene === "listen" || actor.scene === "groom" || actor.scene === "cheese" || actor.scene === "yawn")
        loops: Animation.Infinite
        NumberAnimation {
            to: actor.scene === "yawn" ? 1.055 : (actor.scene === "sleep" ? 1.032 : 1.018)
            duration: actor.scene === "yawn" ? 780 : (actor.scene === "sleep" ? 1900 : 1450)
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            to: 1.0
            duration: actor.scene === "yawn" ? 780 : (actor.scene === "sleep" ? 1900 : 1450)
            easing.type: Easing.InOutSine
        }
    }

    SequentialAnimation on bodyTilt {
        running: actor.visible && (actor.scene === "sniff" || actor.scene === "listen" || actor.scene === "groom" || actor.scene === "dance")
        loops: Animation.Infinite
        NumberAnimation {
            to: (actor.isCartoonStyle ? 1.45 : 1.0) * (actor.scene === "dance" ? 6.0 : (actor.scene === "listen" ? 3.2 : (actor.scene === "groom" ? 2.4 : 2.5)))
            duration: actor.scene === "dance" ? 240 : (actor.scene === "listen" ? 750 : (actor.scene === "groom" ? 420 : 280))
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            to: (actor.isCartoonStyle ? 1.45 : 1.0) * (actor.scene === "dance" ? -6.0 : (actor.scene === "listen" ? -2.8 : (actor.scene === "groom" ? -2.0 : -1.8)))
            duration: actor.scene === "dance" ? 240 : (actor.scene === "listen" ? 820 : (actor.scene === "groom" ? 440 : 310))
            easing.type: Easing.InOutSine
        }
    }

    onSceneChanged: {
        if (scene !== "sniff" && scene !== "listen" && scene !== "groom" && scene !== "dance") {
            bodyTilt = 0.0
        }
        if (scene !== "walk" && scene !== "scurry" && scene !== "dance") {
            walkBob = 0.0
        }
    }

    SequentialAnimation on walkBob {
        running: actor.visible && (actor.scene === "walk" || actor.scene === "scurry" || actor.scene === "dance")
        loops: Animation.Infinite
        NumberAnimation {
            to: (actor.isCartoonStyle ? 1.45 : 1.0) * (actor.scene === "dance" ? -11.0 : (actor.scene === "scurry" ? -7.0 : -4.5))
            duration: actor.scene === "dance" ? 130 : (actor.scene === "scurry" ? 75 : 165)
            easing.type: Easing.OutQuad
        }
        NumberAnimation {
            to: 0.0
            duration: actor.scene === "dance" ? 130 : (actor.scene === "scurry" ? 75 : 165)
            easing.type: Easing.InQuad
        }
    }

    Item {
        id: visualRig
        anchors.fill: parent
        x: actor.coffeeJitterX
        y: actor.hopOffset + actor.walkBob
        opacity: (actor.isHoloStyle ? actor.holoPulseOpacity : 1.0) * actor.teleportOpacity
        transformOrigin: actor.scene === "roll" ? Item.Center : Item.Bottom
        rotation: actor.scene === "roll"
            ? actor.rollAngle
            : (actor.facingRight ? actor.bodyTilt : -actor.bodyTilt)

        transform: [
            Scale {
                origin.x: visualRig.width / 2
                origin.y: visualRig.height
                xScale: (actor.facingRight ? 1.0 : -1.0) * actor.teleportScaleX
                yScale: actor.breathScale * actor.teleportScaleY
            }
        ]

        // Preloaded sprite stack guarantees zero flicker on frame swaps
        Item {
            id: spriteStack
            anchors.fill: parent

            Repeater {
                model: actor.activeSpriteKeys
                delegate: Image {
                    required property string modelData
                    anchors.fill: parent
                    source: Qt.resolvedUrl("assets/sprites/" + actor.spriteFolder + "/" + modelData + ".png")
                    visible: actor.resolvedSpriteName === modelData
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                    mipmap: true
                    asynchronous: false
                    cache: true
                }
            }
        }

        // Subtle live glowing scanline sweep across the Hologram mouse
        Rectangle {
            id: holoScanSweep
            visible: actor.isHoloStyle && actor.visible
            width: parent.width * 0.72
            height: 4
            radius: 2
            anchors.horizontalCenter: parent.horizontalCenter
            color: actor.scene === "startle" ? "#ff3366" : "#00f0ff"
            opacity: 0.0
            y: 0

            SequentialAnimation {
                running: holoScanSweep.visible
                loops: Animation.Infinite
                PauseAnimation { duration: 1800 }
                ParallelAnimation {
                    NumberAnimation {
                        target: holoScanSweep
                        property: "y"
                        from: actor.height * 0.14
                        to: actor.height * 0.88
                        duration: 1150
                        easing.type: Easing.InOutSine
                    }
                    SequentialAnimation {
                        NumberAnimation { target: holoScanSweep; property: "opacity"; from: 0.0; to: 0.28; duration: 240 }
                        PauseAnimation { duration: 670 }
                        NumberAnimation { target: holoScanSweep; property: "opacity"; to: 0.0; duration: 240 }
                    }
                }
            }
        }
    }
}
