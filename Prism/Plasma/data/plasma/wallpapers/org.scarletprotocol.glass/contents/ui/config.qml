// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami
Kirigami.FormLayout {
    id: page
    property var configDialog
    property var wallpaperConfiguration
    property var parentLayout
    signal configurationChanged()
    property alias cfg_Intensity: f0.currentIndex
    property int cfg_IntensityDefault
    property alias cfg_Rain: f2.checked
    property bool cfg_RainDefault
    property alias cfg_Beams: f3.checked
    property bool cfg_BeamsDefault
    property alias cfg_Beacons: f4.checked
    property bool cfg_BeaconsDefault
    property alias cfg_Clock: f5.checked
    property bool cfg_ClockDefault
    property alias cfg_BatterySaver: f6.checked
    property bool cfg_BatterySaverDefault
    property alias cfg_PauseCovered: f7.checked
    property bool cfg_PauseCoveredDefault
    Controls.ComboBox {
        id: f0
        Kirigami.FormData.label: qsTr("Lighting")
        model: [qsTr("Still"), qsTr("Slow"), qsTr("Balanced"), qsTr("Vivid")]
        onActivated: page.configurationChanged()
    }
    Controls.CheckBox { id: f2; text: qsTr("Moving water beads"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f3; text: qsTr("Moving reflections"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f4; text: qsTr("Lamp glow"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f5; text: qsTr("Show clock and date"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f6; text: qsTr("Pause on battery below 20%"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f7; text: qsTr("Pause behind maximized windows"); onToggled: page.configurationChanged() }
}
