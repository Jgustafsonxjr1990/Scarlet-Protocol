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
    Satin {
        id: canvas
        anchors.fill: parent
        playing: root.visible && !!root.opts && !root.reserve
            && (!root.opts.PauseCovered || covered.count === 0)
        reduceMotion: Kirigami.Units.longDuration === 0 || (!!root.opts && root.opts.ReduceMotion)
        speed: root.opts ? root.opts.Speed : 0
        glow: root.opts ? root.opts.Glow : 100
        orientation: root.opts ? root.opts.Orientation : 0
        position: root.opts ? root.opts.Position : 0
        texture: !root.opts || root.opts.Texture
        dim: root.opts ? root.opts.Dim : 0
        clock: !!root.opts && root.opts.Clock
    }
    ScarletRim { strength: canvas.energy }
}
