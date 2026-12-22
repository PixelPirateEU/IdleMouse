import QtQuick

Item {
    id: controller

    // Inputs from main.qml
    property real stageWidth: 640
    property real stageHeight: 240
    property real configuredMouseSize: 180
    property string mouseStyle: "holo"
    property bool shouldShow: false
    property int idleElapsedSeconds: 0

    readonly property bool supportsFunExtraScenes: mouseStyle === "holo" || mouseStyle === "bluey"

    // Scene toggles from configuration
    property bool enableCheese: true
    property bool enableGroom: true
    property bool enableSleep: true
    property bool enableDance: true
    property bool enableJump: true
    property bool enableTeleport: true
    property bool enableStartleExit: true

    // Fun extra scene toggles (HoloHUD & Bluey only)
    property bool enableHacker: true
    property bool enableChase: true
    property bool enableKnock: true
    property bool enableRoll: true
    property bool enableBubbles: true
    property bool enableCoffee: true
    property bool enableJetpack: true
    property bool enableJuggle: true

    // Outputs for MouseActor & ParticleOverlay
    readonly property real effectiveMouseSize: Math.max(72, Math.min(configuredMouseSize, stageHeight * 0.94, stageWidth * 0.92))
    readonly property real minX: 4
    readonly property real maxX: Math.max(minX, stageWidth - effectiveMouseSize - 4)
    readonly property real actorY: Math.max(0, stageHeight - effectiveMouseSize)

    property real actorX: (minX + maxX) / 2
    property real actorOpacity: 0.0
    property real hopOffset: 0.0
    property real rollAngle: 0.0
    property real coffeeJitterX: 0.0
    property real chaseTargetX: 200.0
    property real chaseTargetY: 40.0
    property int knockPulse: 0
    property real teleportScaleX: 1.0
    property real teleportScaleY: 1.0
    property real teleportOpacity: 1.0
    property real teleportBeamX: 0.0
    property bool facingRight: true
    property string currentScene: "idle"
    property string currentSprite: "idle_open"
    property bool mouseVisible: false

    // Internal state
    property string _lifecycle: "hidden" // hidden | appearing | active | startled | scurrying
    property string _lastScene: ""
    property int _frameIndex: 0
    property int _blinkPhase: 0
    property bool _doubleBlinkPending: false
    property int _choreoStepsLeft: 0
    property bool _choreoDirRight: true
    property real _jumpPeakHeight: 62.0
    property real _teleportTargetX: 0.0
    property int _teleportsLeft: 0
    property int _subPhase: 0

    function randomRange(minVal, maxVal) {
        return minVal + Math.random() * (maxVal - minVal)
    }

    function clampX(val) {
        return Math.max(minX, Math.min(maxX, val))
    }

    function stopAllMotion() {
        sceneTimer.stop()
        frameTimer.stop()
        blinkTimer.stop()
        blinkCloseTimer.stop()
        walkAnim.stop()
        danceMoveAnim.stop()
        jumpStepAnim.stop()
        jumpPauseTimer.stop()
        teleportAnim.stop()
        teleportNextTimer.stop()
        rollAnim.stop()
        jetpackAnim.stop()
        chaseStepAnim.stop()
        coffeeJitterAnim.stop()
        subPhaseTimer.stop()
        scurryAnim.stop()
        fadeAnim.stop()
        startleTimer.stop()
        hopAnim.stop()
        _choreoStepsLeft = 0
        _teleportsLeft = 0
        _subPhase = 0
        hopOffset = 0
        rollAngle = 0
        coffeeJitterX = 0
        teleportScaleX = 1.0
        teleportScaleY = 1.0
        teleportOpacity = 1.0
    }

    function enterStage() {
        stopAllMotion()
        mouseVisible = true
        _lifecycle = "appearing"
        _lastScene = ""

        const canWalkIn = (maxX - minX) >= effectiveMouseSize * 0.65
        if (canWalkIn) {
            const fromLeft = Math.random() < 0.5
            facingRight = fromLeft
            actorX = fromLeft ? -effectiveMouseSize * 0.55 : stageWidth - effectiveMouseSize * 0.45
            const targetX = clampX(fromLeft
                ? randomRange(minX + (maxX - minX) * 0.15, minX + (maxX - minX) * 0.42)
                : randomRange(minX + (maxX - minX) * 0.58, minX + (maxX - minX) * 0.85))

            actorOpacity = 0.0
            fadeAnim.to = 1.0
            fadeAnim.duration = 420
            fadeAnim.restart()

            startWalkTo(targetX, false, function() {
                if (_lifecycle === "appearing") {
                    _lifecycle = "active"
                    enterIdleSit(1800, 3200)
                }
            })
        } else {
            actorX = clampX((minX + maxX) / 2)
            facingRight = true
            currentScene = "idle"
            currentSprite = "idle_open"
            actorOpacity = 0.0
            fadeAnim.to = 1.0
            fadeAnim.duration = 450
            fadeAnim.restart()
            _lifecycle = "active"
            enterIdleSit(1600, 3000)
        }
    }

    function handleUserReturned() {
        if (_lifecycle === "hidden" || _lifecycle === "startled" || _lifecycle === "scurrying") {
            return
        }
        stopAllMotion()

        if (!enableStartleExit) {
            _lifecycle = "scurrying"
            fadeAnim.to = 0.0
            fadeAnim.duration = 160
            fadeAnim.restart()
            startleTimer.interval = 180
            startleTimer.restart()
            return
        }

        // Phase 1: Cute startled jump + "!"
        _lifecycle = "startled"
        currentScene = "startle"
        currentSprite = "startle"
        hopAnim.restart()

        startleTimer.interval = 240
        startleTimer.restart()
    }

    function beginScurryOut() {
        _lifecycle = "scurrying"
        currentScene = "scurry"
        _frameIndex = 0
        currentSprite = "walk_1"
        frameTimer.interval = 70
        frameTimer.restart()

        // Sprint toward the nearest horizontal edge
        const distLeft = actorX - minX
        const distRight = maxX - actorX
        const goRight = distRight < distLeft
        facingRight = goRight
        const exitX = goRight ? stageWidth + effectiveMouseSize * 0.2 : -effectiveMouseSize * 1.2

        scurryAnim.to = exitX
        scurryAnim.duration = 380
        scurryAnim.restart()

        fadeAnim.to = 0.0
        fadeAnim.duration = 360
        fadeAnim.restart()
    }

    function finishHide() {
        stopAllMotion()
        _lifecycle = "hidden"
        mouseVisible = false
        actorOpacity = 0.0
        currentScene = "idle"
        currentSprite = "idle_open"
    }

    function enterIdleSit(minMs, maxMs) {
        frameTimer.stop()
        currentScene = "idle"
        currentSprite = "idle_open"
        scheduleNextBlink()
        sceneTimer.interval = Math.round(randomRange(minMs || 2200, maxMs || 4800))
        sceneTimer.restart()
    }

    function scheduleNextBlink() {
        blinkTimer.stop()
        blinkCloseTimer.stop()
        if (_lifecycle !== "active" || currentScene !== "idle") {
            return
        }
        blinkTimer.interval = Math.round(randomRange(2000, 5200))
        blinkTimer.restart()
    }

    function triggerBlinkNow() {
        if (currentScene !== "idle") {
            return
        }
        currentSprite = "idle_blink"
        _doubleBlinkPending = Math.random() < 0.28
        blinkCloseTimer.interval = 140
        blinkCloseTimer.restart()
    }

    function pickNextScene() {
        if (_lifecycle !== "active") {
            return
        }
        blinkTimer.stop()
        blinkCloseTimer.stop()

        let candidates = []
        candidates.push({ name: "sniff", weight: 22 })
        candidates.push({ name: "listen", weight: 22 })

        if ((maxX - minX) >= effectiveMouseSize * 0.35) {
            candidates.push({ name: "walk", weight: 28 })
        }
        if (enableCheese) {
            candidates.push({ name: "cheese", weight: 16 })
        }
        if (enableGroom) {
            candidates.push({ name: "groom", weight: 16 })
        }
        if (enableDance) {
            candidates.push({ name: "dance", weight: 20 })
        }
        if (enableJump) {
            candidates.push({ name: "jump", weight: 20 })
        }
        if (enableTeleport) {
            candidates.push({ name: "teleport", weight: 22 })
        }
        if (supportsFunExtraScenes) {
            if (enableHacker)  candidates.push({ name: "hacker",  weight: 18 })
            if (enableChase)   candidates.push({ name: "chase",   weight: 18 })
            if (enableKnock)   candidates.push({ name: "knock",   weight: 16 })
            if (enableRoll)    candidates.push({ name: "roll",    weight: 16 })
            if (enableBubbles) candidates.push({ name: "bubbles", weight: 16 })
            if (enableCoffee)  candidates.push({ name: "coffee",  weight: 16 })
            if (enableJetpack) candidates.push({ name: "jetpack", weight: 18 })
            if (enableJuggle)  candidates.push({ name: "juggle",  weight: 16 })
        }
        if (enableSleep && idleElapsedSeconds >= 120) {
            candidates.push({ name: "sleep", weight: 14 })
        }

        // Prevent immediate repetition of the same scene
        let filtered = candidates.filter(function(c) { return c.name !== _lastScene })
        if (filtered.length === 0) {
            filtered = candidates
        }

        let totalWeight = 0
        for (let i = 0; i < filtered.length; ++i) {
            totalWeight += filtered[i].weight
        }
        let roll = Math.random() * totalWeight
        let chosen = filtered[0].name
        for (let j = 0; j < filtered.length; ++j) {
            roll -= filtered[j].weight
            if (roll <= 0) {
                chosen = filtered[j].name
                break
            }
        }

        runScene(chosen)
    }

    function runScene(sceneName) {
        stopSceneTimersOnly()
        _lastScene = sceneName
        _frameIndex = 0

        if (sceneName === "blink") {
            currentScene = "idle"
            currentSprite = "idle_open"
            triggerBlinkNow()
            sceneTimer.interval = 2200
            sceneTimer.restart()
            return
        }

        if (sceneName === "sniff") {
            currentScene = "sniff"
            currentSprite = "sniff_1"
            frameTimer.interval = 340
            frameTimer.restart()
            sceneTimer.interval = Math.round(randomRange(2800, 4500))
            sceneTimer.restart()
            return
        }

        if (sceneName === "listen") {
            currentScene = "listen"
            currentSprite = "listen_1"
            frameTimer.interval = 780
            frameTimer.restart()
            sceneTimer.interval = Math.round(randomRange(3200, 5000))
            sceneTimer.restart()
            return
        }

        if (sceneName === "cheese") {
            currentScene = "cheese"
            currentSprite = "cheese_1"
            frameTimer.interval = 420
            frameTimer.restart()
            sceneTimer.interval = Math.round(randomRange(4200, 6400))
            sceneTimer.restart()
            return
        }

        if (sceneName === "groom") {
            currentScene = "groom"
            currentSprite = "groom_1"
            frameTimer.interval = 460
            frameTimer.restart()
            sceneTimer.interval = Math.round(randomRange(3400, 5200))
            sceneTimer.restart()
            return
        }

        if (sceneName === "sleep" || sceneName === "yawn") {
            currentScene = "yawn"
            currentSprite = "yawn"
            sceneTimer.interval = 1650
            sceneTimer.restart()
            return
        }

        if (sceneName === "walk") {
            const span = maxX - minX
            if (span < 24) {
                enterIdleSit(1500, 2800)
                return
            }
            // Pick a target sufficiently far away from current actorX
            let target = actorX
            for (let tries = 0; tries < 6; ++tries) {
                const candidate = randomRange(minX, maxX)
                if (Math.abs(candidate - actorX) >= Math.min(span * 0.35, 160)) {
                    target = candidate
                    break
                }
                target = candidate
            }
            facingRight = target >= actorX
            startWalkTo(target, false, function() {
                if (_lifecycle === "active") {
                    enterIdleSit(2000, 4200)
                }
            })
            return
        }

        if (sceneName === "dance") {
            startDanceRoutine()
            return
        }

        if (sceneName === "jump") {
            startJumpRoutine()
            return
        }

        if (sceneName === "teleport") {
            startTeleportRoutine()
            return
        }

        // Extra fun scenes (exclusive to HoloHUD & Bluey styles)
        if (supportsFunExtraScenes) {
            if (sceneName === "hacker") {
                currentScene = "hacker"
                currentSprite = "hacker_1"
                frameTimer.interval = 180
                frameTimer.restart()
                sceneTimer.interval = Math.round(randomRange(4400, 6200))
                sceneTimer.restart()
                return
            }
            if (sceneName === "chase") {
                startChaseRoutine()
                return
            }
            if (sceneName === "knock") {
                startKnockRoutine()
                return
            }
            if (sceneName === "roll") {
                startRollRoutine()
                return
            }
            if (sceneName === "bubbles") {
                startBubblesRoutine()
                return
            }
            if (sceneName === "coffee") {
                startCoffeeRoutine()
                return
            }
            if (sceneName === "jetpack") {
                startJetpackRoutine()
                return
            }
            if (sceneName === "juggle") {
                currentScene = "juggle"
                currentSprite = "juggle_1"
                frameTimer.interval = 280
                frameTimer.restart()
                sceneTimer.interval = Math.round(randomRange(4400, 6200))
                sceneTimer.restart()
                return
            }
        }

        if (sceneName === "startle") {
            // Preview startle without permanently hiding when in preview mode
            currentScene = "startle"
            currentSprite = "startle"
            hopAnim.restart()
            sceneTimer.interval = 1300
            sceneTimer.restart()
            return
        }

        enterIdleSit(2000, 4000)
    }

    function stopSceneTimersOnly() {
        sceneTimer.stop()
        frameTimer.stop()
        blinkTimer.stop()
        blinkCloseTimer.stop()
        walkAnim.stop()
        danceMoveAnim.stop()
        jumpStepAnim.stop()
        jumpPauseTimer.stop()
        teleportAnim.stop()
        teleportNextTimer.stop()
        rollAnim.stop()
        jetpackAnim.stop()
        chaseStepAnim.stop()
        coffeeJitterAnim.stop()
        subPhaseTimer.stop()
        _choreoStepsLeft = 0
        _teleportsLeft = 0
        _subPhase = 0
        hopOffset = 0
        rollAngle = 0
        coffeeJitterX = 0
        teleportScaleX = 1.0
        teleportScaleY = 1.0
        teleportOpacity = 1.0
    }

    // --- 8 Fun Extra Scene Routines (HoloHUD & Bluey) ---

    function startChaseRoutine() {
        currentScene = "chase"
        currentSprite = "chase_1"
        frameTimer.interval = 210
        frameTimer.restart()
        _choreoDirRight = (maxX - actorX) >= (actorX - minX)
        facingRight = _choreoDirRight
        _choreoStepsLeft = Math.floor(randomRange(3, 5))
        chaseTargetX = actorX + effectiveMouseSize * (facingRight ? 0.95 : -0.05)
        chaseTargetY = Math.max(22, actorY + effectiveMouseSize * 0.12)
        runNextChaseStep()
    }

    function runNextChaseStep() {
        if (_lifecycle !== "active" || currentScene !== "chase") {
            return
        }
        if (_choreoStepsLeft <= 0) {
            hopOffset = 0
            enterIdleSit(2000, 4000)
            return
        }
        _choreoStepsLeft -= 1

        const span = maxX - minX
        const step = span >= 50 ? Math.min(span * 0.58, randomRange(110, 210)) : 0
        let target = actorX
        if (step > 0) {
            if (_choreoDirRight && actorX + step > maxX) _choreoDirRight = false
            else if (!_choreoDirRight && actorX - step < minX) _choreoDirRight = true
            target = clampX(_choreoDirRight ? (actorX + step) : (actorX - step))
            facingRight = target >= actorX
        } else {
            facingRight = !facingRight
        }

        chaseActorXAnim.to = target
        chaseTargetXAnim.to = Math.max(24, Math.min(stageWidth - 24, target + effectiveMouseSize * (facingRight ? 0.85 : 0.15)))
        chaseTargetYAnim.to = Math.max(18, actorY + randomRange(4, effectiveMouseSize * 0.24))
        chaseStepAnim.restart()
    }

    function startKnockRoutine() {
        currentScene = "knock"
        currentSprite = "knock_1"
        _subPhase = 0
        knockPulse += 1
        subPhaseTimer.interval = 520
        subPhaseTimer.restart()
    }

    function startRollRoutine() {
        currentScene = "roll"
        currentSprite = "roll_1"
        rollAngle = 0
        const span = maxX - minX
        _choreoDirRight = (maxX - actorX) >= (actorX - minX)
        facingRight = _choreoDirRight
        const dist = span >= 40 ? Math.min(span * 0.65, randomRange(140, 240)) : 0
        const target = clampX(_choreoDirRight ? (actorX + dist) : (actorX - dist))
        rollMoveX.to = target
        rollSpinAnim.from = 0
        rollSpinAnim.to = _choreoDirRight ? 360 : -360
        rollAnim.restart()
    }

    function startBubblesRoutine() {
        currentScene = "bubbles"
        currentSprite = "bubbles_1"
        _subPhase = 0
        subPhaseTimer.interval = 1400
        subPhaseTimer.restart()
    }

    function startCoffeeRoutine() {
        currentScene = "coffee"
        currentSprite = "coffee_1"
        _subPhase = 0
        subPhaseTimer.interval = 2500
        subPhaseTimer.restart()
    }

    function startJetpackRoutine() {
        currentScene = "jetpack"
        currentSprite = "jetpack_1"
        frameTimer.interval = 110
        frameTimer.restart()

        const span = maxX - minX
        _choreoDirRight = (maxX - actorX) >= (actorX - minX)
        facingRight = _choreoDirRight
        const target = span >= 40
            ? (_choreoDirRight ? maxX - 8 : minX + 8)
            : actorX
        const dist = Math.abs(target - actorX)
        const dur = Math.max(1100, Math.round((dist / 220.0) * 1000))

        jetpackMoveX.to = target
        jetpackMoveX.duration = dur
        jetpackRise.to = -Math.max(48, Math.min(86, stageHeight * 0.36))
        jetpackRise.duration = Math.round(dur * 0.35)
        jetpackCruise.duration = Math.round(dur * 0.30)
        jetpackLand.duration = Math.round(dur * 0.35)
        jetpackAnim.restart()
    }

    function triggerRandomExtraScene() {
        if (!supportsFunExtraScenes) {
            triggerTestScene("dance")
            return
        }
        const pool = ["hacker", "chase", "knock", "roll", "bubbles", "coffee", "jetpack", "juggle"]
        const pick = pool[Math.floor(Math.random() * pool.length)]
        triggerTestScene(pick)
    }

    // --- Sci-Fi / Magical Teleport routine across the screen ---
    function startTeleportRoutine() {
        _teleportsLeft = Math.random() < 0.38 ? 2 : 1
        runNextTeleportJump()
    }

    function runNextTeleportJump() {
        if (_lifecycle !== "active") {
            return
        }
        if (_teleportsLeft <= 0) {
            teleportScaleX = 1.0
            teleportScaleY = 1.0
            teleportOpacity = 1.0
            enterIdleSit(2000, 4000)
            return
        }
        _teleportsLeft -= 1

        const span = maxX - minX
        let target = actorX
        if (span >= 36) {
            // Pick a clearly distinct teleport destination across the stage
            for (let tries = 0; tries < 8; ++tries) {
                const candidate = randomRange(minX, maxX)
                if (Math.abs(candidate - actorX) >= Math.min(span * 0.48, 220)) {
                    target = candidate
                    break
                }
                target = candidate
            }
        }
        _teleportTargetX = clampX(target)
        teleportBeamX = actorX
        currentScene = "teleport_out"
        currentSprite = "listen_1"
        teleportScaleX = 1.0
        teleportScaleY = 1.0
        teleportOpacity = 1.0
        teleportAnim.restart()
    }

    // --- Rhythmic dance routine across the screen ---
    function startDanceRoutine() {
        currentScene = "dance"
        _frameIndex = 0
        currentSprite = "dance_1"
        frameTimer.interval = 260
        frameTimer.restart()

        const span = maxX - minX
        // Choose initial direction with more room to boogie across the screen
        _choreoDirRight = (maxX - actorX) >= (actorX - minX)
        facingRight = _choreoDirRight
        _choreoStepsLeft = span >= 50 ? Math.floor(randomRange(3, 5)) : 1
        runNextDanceStep()
    }

    function runNextDanceStep() {
        if (_lifecycle !== "active" || currentScene !== "dance") {
            return
        }
        if (_choreoStepsLeft <= 0) {
            enterIdleSit(2000, 4000)
            return
        }
        _choreoStepsLeft -= 1

        const span = maxX - minX
        if (span < 40) {
            // Narrow widget: groove joyfully in place for ~3.8 s
            sceneTimer.interval = 3800
            sceneTimer.restart()
            return
        }

        const stepDist = Math.min(span * 0.72, randomRange(110, 220))
        let target = _choreoDirRight ? (actorX + stepDist) : (actorX - stepDist)
        if (target > maxX - 6) {
            target = maxX - 6
            _choreoDirRight = false
        } else if (target < minX + 6) {
            target = minX + 6
            _choreoDirRight = true
        } else {
            // Playfully alternate groove direction for the next boogie leg
            _choreoDirRight = !_choreoDirRight
        }

        facingRight = target >= actorX
        const dist = Math.abs(target - actorX)
        danceMoveAnim.to = target
        danceMoveAnim.duration = Math.max(700, Math.round((dist / 135.0) * 1000))
        danceMoveAnim.restart()
    }

    // --- Joyful parabolic leaping routine across the screen ---
    function startJumpRoutine() {
        currentScene = "jump"
        _frameIndex = 0
        currentSprite = "jump_1"
        frameTimer.stop()

        const span = maxX - minX
        _choreoDirRight = (maxX - actorX) >= (actorX - minX)
        facingRight = _choreoDirRight
        _choreoStepsLeft = Math.floor(randomRange(3, 6))
        _jumpPeakHeight = Math.max(36, Math.min(76, stageHeight * 0.34))
        runNextJumpHop()
    }

    function runNextJumpHop() {
        if (_lifecycle !== "active" || currentScene !== "jump") {
            return
        }
        if (_choreoStepsLeft <= 0) {
            hopOffset = 0
            enterIdleSit(2000, 4200)
            return
        }
        _choreoStepsLeft -= 1

        const span = maxX - minX
        let target = actorX
        if (span >= 32) {
            const hopDist = Math.min(span * 0.45, randomRange(90, 155))
            if (_choreoDirRight && actorX + hopDist > maxX) {
                _choreoDirRight = false
            } else if (!_choreoDirRight && actorX - hopDist < minX) {
                _choreoDirRight = true
            }
            target = clampX(_choreoDirRight ? (actorX + hopDist) : (actorX - hopDist))
            facingRight = target >= actorX
        } else {
            facingRight = !facingRight
        }

        currentSprite = "jump_1"
        jumpMoveX.to = target
        jumpStepAnim.restart()
    }

    property var _walkDoneCallback: null

    function startWalkTo(targetX, fast, doneCb) {
        _walkDoneCallback = doneCb || null
        currentScene = fast ? "scurry" : "walk"
        _frameIndex = 0
        currentSprite = "walk_1"
        frameTimer.interval = fast ? 75 : 155
        frameTimer.restart()

        const distance = Math.abs(targetX - actorX)
        const speedPxPerSec = fast ? 520.0 : 105.0
        const dur = Math.max(260, Math.round((distance / speedPxPerSec) * 1000))

        walkAnim.to = targetX
        walkAnim.duration = dur
        walkAnim.restart()
    }

    function triggerTestScene(sceneName) {
        if (!sceneName || sceneName.length === 0) {
            return
        }
        if (_lifecycle === "hidden" || _lifecycle === "startled" || _lifecycle === "scurrying") {
            stopAllMotion()
            mouseVisible = true
            actorOpacity = 1.0
            actorX = clampX(actorX)
            _lifecycle = "active"
        } else if (_lifecycle === "appearing") {
            walkAnim.stop()
            actorOpacity = 1.0
            actorX = clampX(actorX)
            _lifecycle = "active"
        }
        runScene(sceneName)
    }

    onShouldShowChanged: {
        if (shouldShow) {
            if (_lifecycle === "hidden" || _lifecycle === "startled" || _lifecycle === "scurrying") {
                enterStage()
            }
        } else {
            handleUserReturned()
        }
    }

    onStageWidthChanged: {
        if (_lifecycle === "active" && currentScene !== "walk") {
            actorX = clampX(actorX)
        }
    }

    // --- Timers & Animations ---

    Timer {
        id: sceneTimer
        repeat: false
        onTriggered: {
            if (controller._lifecycle !== "active") {
                return
            }
            if (controller.currentScene === "idle") {
                controller.pickNextScene()
            } else if (controller.currentScene === "yawn") {
                // Transition smoothly from yawn into cozy sleep
                controller.currentScene = "sleep"
                controller._frameIndex = 0
                controller.currentSprite = "sleep_1"
                frameTimer.interval = 1400
                frameTimer.restart()
                sceneTimer.interval = Math.round(controller.randomRange(8500, 14500))
                sceneTimer.restart()
            } else {
                controller.enterIdleSit(2200, 4800)
            }
        }
    }

    Timer {
        id: frameTimer
        repeat: true
        onTriggered: {
            controller._frameIndex = (controller._frameIndex + 1) % 4
            switch (controller.currentScene) {
            case "walk":
            case "scurry":
                controller.currentSprite = "walk_" + (controller._frameIndex + 1)
                break
            case "sniff":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "sniff_1" : "sniff_2"
                break
            case "listen":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "listen_1" : "listen_2"
                break
            case "cheese":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "cheese_1" : "cheese_2"
                break
            case "groom":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "groom_1" : "groom_2"
                break
            case "sleep":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "sleep_1" : "sleep_2"
                break
            case "dance":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "dance_1" : "dance_2"
                break
            case "hacker":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "hacker_1" : "hacker_2"
                break
            case "chase":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "chase_1" : "chase_2"
                break
            case "jetpack":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "jetpack_1" : "jetpack_2"
                break
            case "juggle":
                controller.currentSprite = (controller._frameIndex % 2 === 0) ? "juggle_1" : "juggle_2"
                break
            }
        }
    }

    Timer {
        id: blinkTimer
        repeat: false
        onTriggered: controller.triggerBlinkNow()
    }

    Timer {
        id: blinkCloseTimer
        repeat: false
        onTriggered: {
            if (controller.currentScene !== "idle") {
                return
            }
            if (controller.currentSprite === "idle_blink") {
                controller.currentSprite = "idle_open"
                if (controller._doubleBlinkPending) {
                    controller._doubleBlinkPending = false
                    blinkCloseTimer.interval = 130
                    blinkCloseTimer.restart()
                } else {
                    controller.scheduleNextBlink()
                }
            } else {
                controller.currentSprite = "idle_blink"
                blinkCloseTimer.interval = 130
                blinkCloseTimer.restart()
            }
        }
    }

    Timer {
        id: startleTimer
        repeat: false
        onTriggered: {
            if (controller._lifecycle === "startled") {
                controller.beginScurryOut()
            } else if (controller._lifecycle === "scurrying") {
                controller.finishHide()
            }
        }
    }

    NumberAnimation {
        id: walkAnim
        target: controller
        property: "actorX"
        easing.type: Easing.InOutSine
        onFinished: {
            frameTimer.stop()
            const cb = controller._walkDoneCallback
            controller._walkDoneCallback = null
            if (cb) {
                cb()
            }
        }
    }

    NumberAnimation {
        id: danceMoveAnim
        target: controller
        property: "actorX"
        easing.type: Easing.InOutSine
        onFinished: {
            if (controller._lifecycle === "active" && controller.currentScene === "dance") {
                controller.runNextDanceStep()
            }
        }
    }

    ParallelAnimation {
        id: jumpStepAnim
        NumberAnimation {
            id: jumpMoveX
            target: controller
            property: "actorX"
            duration: 540
            easing.type: Easing.Linear
        }
        SequentialAnimation {
            NumberAnimation {
                target: controller
                property: "hopOffset"
                from: 0
                to: -controller._jumpPeakHeight
                duration: 270
                easing.type: Easing.OutQuad
            }
            ScriptAction {
                script: {
                    if (controller.currentScene === "jump") {
                        controller.currentSprite = "jump_2"
                    }
                }
            }
            NumberAnimation {
                target: controller
                property: "hopOffset"
                to: 0
                duration: 270
                easing.type: Easing.InQuad
            }
        }
        onFinished: {
            if (controller._lifecycle === "active" && controller.currentScene === "jump") {
                controller.currentSprite = "idle_open"
                jumpPauseTimer.restart()
            }
        }
    }

    Timer {
        id: jumpPauseTimer
        interval: 130
        repeat: false
        onTriggered: {
            if (controller._lifecycle === "active" && controller.currentScene === "jump") {
                controller.runNextJumpHop()
            }
        }
    }

    SequentialAnimation {
        id: teleportAnim

        // Phase 1: Dematerialize into vertical transporter beam
        ParallelAnimation {
            NumberAnimation {
                target: controller
                property: "teleportScaleX"
                from: 1.0
                to: 0.14
                duration: 340
                easing.type: Easing.InCubic
            }
            NumberAnimation {
                target: controller
                property: "teleportScaleY"
                from: 1.0
                to: 1.38
                duration: 340
                easing.type: Easing.InCubic
            }
            NumberAnimation {
                target: controller
                property: "teleportOpacity"
                from: 1.0
                to: 0.0
                duration: 320
                easing.type: Easing.InQuad
            }
        }

        // Phase 2: Instantaneous warp to target position
        ScriptAction {
            script: {
                controller.actorX = controller._teleportTargetX
                controller.teleportBeamX = controller._teleportTargetX
                controller.facingRight = (controller.actorX <= (controller.minX + controller.maxX) / 2)
                controller.currentScene = "teleport_in"
                controller.currentSprite = "idle_open"
            }
        }
        PauseAnimation { duration: 130 }

        // Phase 3: Materialize with bouncy pop at destination
        ParallelAnimation {
            NumberAnimation {
                target: controller
                property: "teleportScaleX"
                from: 0.14
                to: 1.0
                duration: 380
                easing.type: Easing.OutBack
            }
            NumberAnimation {
                target: controller
                property: "teleportScaleY"
                from: 1.38
                to: 1.0
                duration: 380
                easing.type: Easing.OutBack
            }
            NumberAnimation {
                target: controller
                property: "teleportOpacity"
                from: 0.0
                to: 1.0
                duration: 280
                easing.type: Easing.OutQuad
            }
        }

        onFinished: {
            if (controller._lifecycle !== "active") {
                return
            }
            if (controller._teleportsLeft > 0) {
                controller.currentScene = "idle"
                controller.currentSprite = "listen_1"
                teleportNextTimer.restart()
            } else {
                controller.enterIdleSit(2000, 4200)
            }
        }
    }

    Timer {
        id: teleportNextTimer
        interval: 620
        repeat: false
        onTriggered: {
            if (controller._lifecycle === "active") {
                controller.runNextTeleportJump()
            }
        }
    }

    // --- Animations for the 8 Extra Fun Scenes ---

    ParallelAnimation {
        id: rollAnim
        NumberAnimation {
            id: rollMoveX
            target: controller
            property: "actorX"
            duration: 920
            easing.type: Easing.InOutQuad
        }
        NumberAnimation {
            id: rollSpinAnim
            target: controller
            property: "rollAngle"
            from: 0
            to: 360
            duration: 920
            easing.type: Easing.InOutQuad
        }
        SequentialAnimation {
            NumberAnimation { target: controller; property: "hopOffset"; from: 0; to: -22; duration: 240; easing.type: Easing.OutQuad }
            NumberAnimation { target: controller; property: "hopOffset"; to: 0; duration: 680; easing.type: Easing.OutBounce }
        }
        onFinished: {
            if (controller._lifecycle !== "active") return
            controller.rollAngle = 0
            controller.hopOffset = 0
            controller.currentScene = "roll_dizzy"
            controller.currentSprite = "roll_2"
            sceneTimer.interval = 2200
            sceneTimer.restart()
        }
    }

    ParallelAnimation {
        id: jetpackAnim
        NumberAnimation {
            id: jetpackMoveX
            target: controller
            property: "actorX"
            duration: 1400
            easing.type: Easing.InOutSine
        }
        SequentialAnimation {
            NumberAnimation { id: jetpackRise; target: controller; property: "hopOffset"; from: 0; to: -76; duration: 480; easing.type: Easing.OutQuad }
            PauseAnimation { id: jetpackCruise; duration: 420 }
            NumberAnimation { id: jetpackLand; target: controller; property: "hopOffset"; to: 0; duration: 500; easing.type: Easing.InOutQuad }
        }
        onFinished: {
            frameTimer.stop()
            controller.hopOffset = 0
            if (controller._lifecycle === "active") {
                controller.enterIdleSit(2000, 4000)
            }
        }
    }

    ParallelAnimation {
        id: chaseStepAnim
        NumberAnimation {
            id: chaseActorXAnim
            target: controller
            property: "actorX"
            duration: 720
            easing.type: Easing.InOutSine
        }
        NumberAnimation {
            id: chaseTargetXAnim
            target: controller
            property: "chaseTargetX"
            duration: 680
            easing.type: Easing.InOutQuad
        }
        NumberAnimation {
            id: chaseTargetYAnim
            target: controller
            property: "chaseTargetY"
            duration: 680
            easing.type: Easing.InOutSine
        }
        SequentialAnimation {
            NumberAnimation { target: controller; property: "hopOffset"; from: 0; to: -32; duration: 340; easing.type: Easing.OutQuad }
            NumberAnimation { target: controller; property: "hopOffset"; to: 0; duration: 380; easing.type: Easing.InQuad }
        }
        onFinished: {
            if (controller._lifecycle === "active" && controller.currentScene === "chase") {
                controller.runNextChaseStep()
            }
        }
    }

    SequentialAnimation {
        id: coffeeJitterAnim
        loops: Animation.Infinite
        NumberAnimation { target: controller; property: "coffeeJitterX"; to: 3.5; duration: 45 }
        NumberAnimation { target: controller; property: "coffeeJitterX"; to: -3.5; duration: 45 }
    }

    Timer {
        id: subPhaseTimer
        repeat: false
        onTriggered: {
            if (controller._lifecycle !== "active") return

            if (controller.currentScene === "knock") {
                controller._subPhase += 1
                if (controller._subPhase === 1) {
                    // Second friendly tap on the screen glass
                    controller.knockPulse += 1
                    subPhaseTimer.interval = 560
                    subPhaseTimer.restart()
                } else {
                    // Big cheerful wave!
                    controller.currentSprite = "knock_2"
                    sceneTimer.interval = 2300
                    sceneTimer.restart()
                }
            } else if (controller.currentScene === "bubbles") {
                controller._subPhase += 1
                if (controller._subPhase === 1) {
                    controller.currentScene = "bubbles_watch"
                    controller.currentSprite = "bubbles_2"
                    sceneTimer.interval = 2600
                    sceneTimer.restart()
                }
            } else if (controller.currentScene === "coffee") {
                // Transition from cozy sipping into hilarious wide-eyed caffeine buzz!
                controller.currentScene = "coffee_buzz"
                controller.currentSprite = "coffee_2"
                coffeeJitterAnim.restart()
                subPhaseTimer.interval = 1750
                subPhaseTimer.restart()
            } else if (controller.currentScene === "coffee_buzz") {
                coffeeJitterAnim.stop()
                controller.coffeeJitterX = 0
                controller.enterIdleSit(2000, 4000)
            }
        }
    }

    NumberAnimation {
        id: scurryAnim
        target: controller
        property: "actorX"
        easing.type: Easing.InQuad
        onFinished: controller.finishHide()
    }

    NumberAnimation {
        id: fadeAnim
        target: controller
        property: "actorOpacity"
        easing.type: Easing.InOutQuad
    }

    SequentialAnimation {
        id: hopAnim
        NumberAnimation {
            target: controller
            property: "hopOffset"
            from: 0
            to: -18
            duration: 110
            easing.type: Easing.OutQuad
        }
        NumberAnimation {
            target: controller
            property: "hopOffset"
            to: 0
            duration: 130
            easing.type: Easing.InQuad
        }
    }
}
