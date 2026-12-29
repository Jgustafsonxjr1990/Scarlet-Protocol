// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
// The art and effects share a crop transform. Keep the image independent so
// missing particle support, low power or a covered screen always leaves a still.
Item {
    id: scene
    property int intensity: 2
    property bool playing: true
    property bool sparks: true
    property bool rain: true
    property bool beacons: true
    property bool beams: true
    property bool viaduct: false
    property bool traffic: true
    property bool clouds: true
    property bool reduceMotion: false
    readonly property bool animating: visible && playing && !reduceMotion && intensity > 0 &&
                                     width > 1 && height > 1 && picture.status === Image.Ready
    readonly property real ratio: Math.max(width / 1586, height / 992)
    readonly property bool ready: picture.status === Image.Ready
    clip: true
    Rectangle { anchors.fill: parent; color: "#110e16" }
    Item {
        width: 1586; height: 992
        anchors.centerIn: parent
        scale: scene.ratio
        Image {
            id: picture
            source: scene.viaduct ? "Afterglow.png" : "Skyline.png"; anchors.fill: parent
            smooth: true; mipmap: true
        }
        Loader {
            active: scene.clouds && scene.ready
            sourceComponent: Storm { playing: scene.animating; viaduct: scene.viaduct }
        }
        Loader {
            id: animated
            anchors.fill: parent
            active: scene.animating
            sourceComponent: Component {
                Item {
                    id: night
                    CityLights { anchors.fill: parent; viaduct: scene.viaduct; beams: scene.beams; signs: scene.beacons; traffic: scene.traffic }
                    // Expanding ellipses stay on the surface of the water and the wet rooftop.
                    Repeater {
                        model: scene.rain ? [0,12,30,46][Math.max(0,Math.min(scene.intensity,3))] : 0
                        delegate: Item {
                            id: ripple
                            required property int index
                            property int seq: index*43 + 7
                            function relocate() {
                                seq = (seq * 69069 + 1) % 65536
                                const t = seq / 65536
                                x = 38+t*1512
                                y = (scene.viaduct ? 878:788) + ((seq*223)%(scene.viaduct ? 115:203))
                            }
                            Rectangle {
                                width: 44; height: 44; x: -22; y: -22; radius: 22
                                transform: Scale { origin.y: 22; yScale: .22 }
                                color: "transparent"; border.color: "#ff9cad"; border.width: 1.6
                            }
                            opacity: 0
                            SequentialAnimation {
                                loops: Animation.Infinite; running: true
                                PauseAnimation { duration: 260 + (ripple.index * 613)%1897 }
                                ScriptAction { script: ripple.relocate() }
                                ParallelAnimation {
                                    NumberAnimation { target: ripple; property: "scale"; from: .13; to: .66 + (ripple.index%4)*.14; duration: 860; easing.type: Easing.OutQuad }
                                    NumberAnimation { target: ripple; property: "opacity"; from: .52; to: 0; duration: 860 }
                                }
                            }
                        }
                    }
                    Loader {
                        id: weather
                        anchors.fill: parent
                        active: scene.sparks || scene.rain
                        source: "Weather.qml"
                        onLoaded: {
                            item.intensity = Qt.binding(function() { return scene.intensity })
                            item.sparks = Qt.binding(function() { return scene.sparks })
                            item.rain = Qt.binding(function() { return scene.rain })
                        }
                    }
                }
            }
        }
    }
}
