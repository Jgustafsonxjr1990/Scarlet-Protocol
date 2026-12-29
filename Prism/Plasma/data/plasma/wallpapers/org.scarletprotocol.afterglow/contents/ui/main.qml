// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.private.battery as Battery
import org.kde.taskmanager as Tasks
import org.kde.kirigami as Kirigami
WallpaperItem {
    id: root
    accentColor: "#ff0051"
    Battery.BatteryControlModel { id: battery }
    Tasks.ActivityInfo { id: current }
    Tasks.TasksModel {
        id: covered
        filterByCurrentVirtualDesktop: true
        filterByActivity: current.currentActivity.length > 0
        activity: current.currentActivity
        filterByScreen: true
        screenGeometry: Qt.rect(root.Screen.virtualX, root.Screen.virtualY, root.Screen.width, root.Screen.height)
        filterMinimized: true
        filterNotMaximized: true
        filterHidden: true
    }
    readonly property var opts: root.configuration
    readonly property bool reserve: !!opts && opts.BatterySaver && battery.hasInternalBatteries &&
                                    !battery.pluggedIn && battery.percent < 20
    AfterglowScene {
        id: canvas
        anchors.fill: parent
        intensity: root.opts ? root.opts.Intensity : 0
        playing: root.visible && !!root.opts && !root.reserve && (!root.opts.PauseCovered || covered.count === 0)
        reduceMotion: Kirigami.Units.longDuration === 0
        sparks: !!root.opts && root.opts.Sparks
        rain: !!root.opts && root.opts.Rain
        beacons: !!root.opts && root.opts.Beacons
        beams: !!root.opts && root.opts.Beams
        viaduct: !!root.opts && root.opts.Viaduct
        traffic: !!root.opts && root.opts.Traffic
    }
    // Optional and non-interactive. Time never takes a click from Folder View.
    Loader {
        active: root.visible && !!root.opts && root.opts.Clock
        x: parent.width*.072; y: parent.height*.16
        sourceComponent: Column {
            property date now: new Date()
            id: stamp
            Timer { interval: 10000; running: true; repeat: true; onTriggered: stamp.now = new Date() }
            Text {
                color: "#ff4567"; font.family: "Lato"; font.weight: Font.Light
                font.pixelSize: Math.max(32,Math.min(92,root.width*.053))
                text: Qt.formatTime(stamp.now, "HH:mm")
                style: Text.Raised; styleColor: "#99000000"
            }
            Row {
                spacing: 12
                Image { source: "slashes.svg"; width: 21; height: 21 }
                Text {
                    color: "#ff7186"; font.pixelSize: Math.max(12,Math.min(18,root.width*.011)); font.letterSpacing: 1
                    anchors.verticalCenter: parent.verticalCenter
                    text: Qt.formatDate(stamp.now, "ddd, d MMMM")
                }
            }
        }
    }
    ScarletRim {  }
}
