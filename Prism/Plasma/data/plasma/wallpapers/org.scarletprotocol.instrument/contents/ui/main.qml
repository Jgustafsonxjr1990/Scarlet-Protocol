// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.private.battery as Battery
import org.kde.taskmanager as Tasks
import org.kde.kirigami as K
WallpaperItem {
    id: root
    accentColor: "#f42335"
    Battery.BatteryControlModel { id: power }
    Tasks.ActivityInfo { id: current }
    Tasks.TasksModel {
        id: covered
        filterByCurrentVirtualDesktop: true
        filterByActivity: current.currentActivity.length>0
        activity: current.currentActivity
        filterByScreen: true
        screenGeometry: Qt.rect(root.Screen.virtualX, root.Screen.virtualY, root.Screen.width, root.Screen.height)
        filterMinimized: true
        filterNotMaximized: true
        filterHidden: true
    }
    readonly property var opts: root.configuration
    readonly property bool lowPower: !!opts && opts.BatterySaver && power.hasInternalBatteries && !power.pluggedIn && power.percent < 20
    Socket {
        anchors.fill: parent
        play: root.visible && !!root.opts && !root.lowPower && K.Units.longDuration>0 && (!root.opts.PauseCovered || covered.count===0)
        speed: root.opts ? root.opts.Speed:0
        readout: root.opts ? root.opts.Readout:0
        rails: !!root.opts && root.opts.Rails
        beam: !!root.opts && root.opts.Beam
        dial: !!root.opts && root.opts.Dial
    }
    ScarletRim {  }
}
