// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Window
Item {
    id: sky
    property bool viaduct: false
    property bool playing: true
    width: 1586; height: 533
    readonly property bool gpu: GraphicsInfo.api !== GraphicsInfo.Software && GraphicsInfo.api !== GraphicsInfo.Unknown
    // Half-size procedural layer. The city and rain remain full resolution.
    ShaderEffect {
        anchors.fill: parent
        visible: sky.gpu && status !== ShaderEffect.Error
        property real elapsed: 1.75
        property real closeView: sky.viaduct ? 1.0 : 0.0
        layer.enabled: true
        layer.smooth: true
        layer.textureSize: Qt.size(694,234)
        fragmentShader: "storm.frag.qsb"
        NumberAnimation on elapsed {
            from: 1.75; to: 14401.75; duration: 14400000
            loops: Animation.Infinite; running: sky.playing && sky.visible && sky.gpu
        }
        onStatusChanged: if (status===ShaderEffect.Error) console.warn("Storm shader:",log)
    }
    Repeater {
        model: sky.gpu ? 0:3
        delegate: Image {
            required property int index
            source: "glow.svg"
            width: 980; height: 350; x: -200+index*527
            y: -58+index*12
            opacity: .32
            SequentialAnimation on opacity {
                running: sky.playing; loops: Animation.Infinite
                NumberAnimation { from: .18; to: .46; duration: 3450; easing.type: Easing.InOutSine }
                NumberAnimation { to: .18; duration: 3900; easing.type: Easing.InOutSine }
            }
        }
    }
}
