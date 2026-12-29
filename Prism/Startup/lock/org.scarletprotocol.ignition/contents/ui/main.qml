// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

WallpaperItem {
    id: root
    accentColor: "#ff0051"
    readonly property int level: configuration ? configuration.Intensity : 2
    Rectangle { anchors.fill: parent; color: "#101116" }
    BlackGlass {
        id: glass
        anchors.fill: parent
        playing: root.visible && root.level > 0
        intensity: root.level
        reduceMotion: Kirigami.Units.longDuration === 0
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "#980d0e14" }
            GradientStop { position: .42; color: "#5f0a0a12" }
            GradientStop { position: .63; color: "#08090910" }
            GradientStop { position: 1; color: "#00090910" }
        }
    }
    Rectangle {
        width: parent.width; height: parent.height*.34
        gradient: Gradient {
            GradientStop { position: 0; color: "#6b07070e" }
            GradientStop { position: 1; color: "#0007070e" }
        }
    }
    Signature {
        x: Math.round(Math.max(24,Math.min(144,root.width*.071)))
        y: Math.round(Math.max(20,root.height*.055))
        compact: root.width<1100 || root.height<676
        visible: root.width>860
    }
    ScarletRim { strength: .62 }
}
