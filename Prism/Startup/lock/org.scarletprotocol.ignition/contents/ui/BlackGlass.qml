// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Window

Item {
    id: scene
    clip: true
    property bool playing: true
    property int intensity: 2
    property bool reduceMotion: false
    readonly property bool ready: picture.status === Image.Ready
    readonly property bool animating: playing && visible && ready && !reduceMotion && intensity > 0
        && Window.window !== null && Window.visibility !== Window.Hidden && Window.visibility !== Window.Minimized
    readonly property bool gpu: GraphicsInfo.api !== GraphicsInfo.Software && GraphicsInfo.api !== GraphicsInfo.Unknown
    readonly property real phase: effect.seconds
    Rectangle { anchors.fill: parent; color: "#101116" }
    Item {
        id: surface
        width: Math.max(scene.width,scene.height*1586/992)
        height: width*992/1586
        x: (scene.width-width)*.87
        y: (scene.height-height)*.5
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
            visible: scene.gpu && scene.ready && status !== ShaderEffect.Error
            property var plate: picture
            property real seconds: 0
            property real startup: scene.reduceMotion || scene.intensity===0 || !scene.playing ? 1 : 0
            property real power: scene.intensity===1 ? .78 : scene.intensity===3 ? 1.17 : 1
            fragmentShader: "glass.frag.qsb"
            Timer {
                interval: scene.intensity===1 ? 50 : 33
                repeat: true
                running: scene.animating && effect.visible
                property double stamp: 0
                onRunningChanged: stamp=0
                onTriggered: {
                    const now = Date.now()
                    const step = stamp === 0 ? interval : Math.max(1,Math.min(150,now-stamp))
                    stamp = now
                    effect.seconds=(effect.seconds+step*.001)%24
                    if(effect.startup < 1) effect.startup=Math.min(1,effect.startup+step/1230)
                }
            }
        }
        // Qt Quick's raster backend has no fragment stage. Each louvre bank
        // still has a separate timed ignition and a moving reflected light.
        Item {
            id: raster
            anchors.fill: parent
            visible: !effect.visible && scene.ready && !scene.reduceMotion && scene.intensity>0
            Repeater {
                model: 3
                delegate: Item {
                    id: blade
                    required property int index
                    width: surface.width*(.035-.001*index)
                    height: surface.height*(.575-.023*index)
                    rotation: 30.36
                    x: surface.width*(.608+.116*index)-width/2
                    y: surface.height*(.513-.024*index)-height/2
                    clip: true
                    opacity: .75
                    Rectangle {
                        anchors.fill: parent
                        color: "#6b0019"
                        opacity: .05
                        SequentialAnimation on opacity {
                            running: scene.animating && raster.visible
                            loops: Animation.Infinite
                            NumberAnimation { from: .06; to: .60; duration: 1370+blade.index*330; easing.type: Easing.InOutSine }
                            NumberAnimation { from: .60; to: .06; duration: 1370+blade.index*330; easing.type: Easing.InOutSine }
                        }
                    }
                    Rectangle {
                        width: parent.width
                        height: parent.height*.5
                        y: parent.height
                        gradient: Gradient {
                            GradientStop { position: 0; color: "#00ff2961" }
                            GradientStop { position: .32; color: "#43ff1748" }
                            GradientStop { position: .48; color: "#dfffbcce" }
                            GradientStop { position: .59; color: "#8fff3659" }
                            GradientStop { position: 1; color: "#00ff2961" }
                        }
                        SequentialAnimation on y {
                            running: scene.animating && raster.visible
                            loops: Animation.Infinite
                            PauseAnimation { duration: 255*blade.index }
                            NumberAnimation { from: blade.height; to: -blade.height*.5; duration: 2380; easing.type: Easing.InOutSine }
                            PauseAnimation { duration: 3620-255*blade.index }
                        }
                    }
                }
            }
        }
    }
}
