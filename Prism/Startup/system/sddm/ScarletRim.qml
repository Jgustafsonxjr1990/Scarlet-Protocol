// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
// Per-screen light spill. Deliberately outside every wallpaper's crop & transform.
Item {
    id: rim
    property real strength: 1
    property bool lit: true
    anchors.fill: parent
    visible: lit && strength>0
    enabled: false
    clip: true
    Repeater {
        model: 4
        delegate: Item {
            id: side
            required property int index
            width: index % 2 ? rim.height : rim.width
            height: Math.max(24,Math.min(56,Math.min(rim.height,rim.width)*.04))
            transformOrigin: Item.TopLeft
            x: index===1 || index===2 ? rim.width : 0
            y: index>=2 ? rim.height : 0
            rotation: index*90
            Rectangle {
                anchors.fill: parent
                opacity: Math.min(1,rim.strength*.85)
                gradient: Gradient {
                    GradientStop { position: 0; color: "#dfff0051" }
                    GradientStop { position: .052; color: "#87ff0051" }
                    GradientStop { position: .14; color: "#5aec0038" }
                    GradientStop { position: .32; color: "#30df0039" }
                    GradientStop { position: .65; color: "#10c90031" }
                    GradientStop { position: 1; color: "#00c90031" }
                }
            }
            Rectangle {
                width: parent.width; height: 2
                color: "#ff0051"; opacity: Math.min(1,.92*rim.strength)
            }
            Rectangle {
                width: parent.width; height: 1
                opacity: Math.min(1,rim.strength)
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "#ffadc0" }
                    GradientStop { position: .19; color: "#ff1148" }
                    GradientStop { position: .50; color: "#e41951" }
                    GradientStop { position: .81; color: "#ff1148" }
                    GradientStop { position: 1; color: "#ffadc0" }
                }
            }
        }
    }
}
