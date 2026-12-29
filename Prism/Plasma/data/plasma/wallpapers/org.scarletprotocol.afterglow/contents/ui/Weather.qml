// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Particles
ParticleSystem {
    id: air
    property int intensity: 2
    property bool sparks: true
    property bool rain: true
    readonly property real factor: [0, .44, 1, 1.75][Math.max(0, Math.min(3,intensity))]
    property real wind: 1
    running: visible && factor > 0
    SequentialAnimation on wind {
        loops: Animation.Infinite; running: air.running
        NumberAnimation { from: .8; to: 1.3; duration: 3700; easing.type: Easing.InOutSine }
        NumberAnimation { to: .6; duration: 4500; easing.type: Easing.InOutSine }
        NumberAnimation { to: .8; duration: 2150; easing.type: Easing.InOutSine }
    }
    ImageParticle {
        groups: ["high"]
        source: "rain.svg"; autoRotation: true; alpha: .38; alphaVariation: .09
    }
    ImageParticle {
        groups: ["near"]
        source: "rain.svg"; autoRotation: true; alpha: .52; alphaVariation: .15
    }
    ImageParticle {
        groups: ["embers"]
        source: "coal.svg"; alpha: .9; alphaVariation: .28
        rotationVariation: 360; rotationVelocityVariation: 245
    }
    Emitter {
        group: "high"; enabled: air.rain
        x: -64; y: -120; width: 2050; height: 1100
        emitRate: air.factor*470; maximumEmitted: 1024
        lifeSpan: 1400; lifeSpanVariation: 180; startTime: 1550
        size: 16; sizeVariation: 5; endSize: 12
        velocity: PointDirection { x: -55*air.wind; xVariation: 24; y: 422; yVariation: 32 }
        acceleration: PointDirection { x: -6; y: 82 }
    }
    Emitter {
        group: "near"; enabled: air.rain
        x: 0; y: -98; width: 2070; height: 110
        emitRate: air.factor*202; maximumEmitted: 650
        lifeSpan: 1360; startTime: 1230
        size: 47; sizeVariation: 9; endSize: 57
        velocity: PointDirection { x: -122*air.wind; xVariation: 30; y: 813; yVariation: 45 }
        acceleration: PointDirection { x: -18; y: 145 }
    }
    Emitter {
        group: "embers"; enabled: air.sparks
        x: 200; y: 545; width: 1370; height: 200
        emitRate: 18*air.factor; maximumEmitted: 270; startTime: 3500
        lifeSpan: 3550; lifeSpanVariation: 950
        size: 7; sizeVariation: 5; endSize: 1.1
        velocity: PointDirection { x: -69*air.wind; xVariation: 47; y: -117; yVariation: 80 }
        acceleration: PointDirection { x: -20; xVariation: 29; y: 18; yVariation: 18 }
    }
}
