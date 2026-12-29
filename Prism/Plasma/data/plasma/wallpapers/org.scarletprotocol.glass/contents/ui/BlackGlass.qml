// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Window
Item {
    id: scene
    clip: true
    property bool playing: true
    property int intensity: 2
    property bool rain: true
    property bool beams: true
    property bool beacons: true
    property bool reduceMotion: false
    readonly property bool ready: picture.status === Image.Ready
    readonly property bool animating: playing && visible && ready && !reduceMotion && intensity > 0
    readonly property bool gpu: GraphicsInfo.api !== GraphicsInfo.Software && GraphicsInfo.api !== GraphicsInfo.Unknown
    Rectangle { anchors.fill: parent; color: "#09090b" }
    Item {
        id: surface
        width: Math.max(scene.width,scene.height*1586/992)
        height: width*992/1586
        x: (scene.width-width)*.86; y: (scene.height-height)*.5
        Image {
            id: picture
            anchors.fill: parent
            source: "Glass.png"
            visible: !effect.visible
            smooth: true
        }
        ShaderEffect {
            id: effect
            anchors.fill: parent
            visible: scene.animating && scene.gpu && status!==ShaderEffect.Error
            property var plate: picture
            property real seconds: 0
            property real power: scene.intensity===1 ? .58 : scene.intensity===3 ? 1.27 : 1
            property real lenses: scene.beacons ? 1 : 0
            property real wet: scene.rain ? 1 : 0
            property real reflection: scene.beams ? 1 : 0
            fragmentShader: "glass.frag.qsb"
            Timer {
                running: effect.visible && scene.animating
                interval: scene.intensity===1 ? 49:32
                repeat: true
                onTriggered: effect.seconds=(effect.seconds+interval*.001*(scene.intensity===1?.64:scene.intensity===3?1.37:1))%24
            }
        }
        Rectangle {
            anchors.fill: parent
            color: "#120107"
            opacity: 0
            visible: !effect.visible && scene.animating
            SequentialAnimation on opacity {
                running: !effect.visible && scene.animating; loops: Animation.Infinite
                NumberAnimation { from: 0; to: .25; duration: 2400; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0; duration: 2400; easing.type: Easing.InOutSine }
            }
        }
    }
}
