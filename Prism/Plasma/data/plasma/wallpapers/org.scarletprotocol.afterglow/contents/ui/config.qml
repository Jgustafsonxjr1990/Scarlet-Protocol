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
    property alias cfg_Sparks: f1.checked
    property bool cfg_SparksDefault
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
    property alias cfg_Viaduct: extra.checked
    property bool cfg_ViaductDefault
    property alias cfg_Traffic: cars.checked
    property bool cfg_TrafficDefault
    Controls.CheckBox { id: extra; text: qsTr("Use the closer industrial viaduct view"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: cars; text: qsTr("Train and traffic"); onToggled: page.configurationChanged() }
    Controls.ComboBox {
        id: f0
        Kirigami.FormData.label: qsTr("Atmosphere")
        model: [qsTr("Still"), qsTr("Light rain"), qsTr("Afterglow"), qsTr("Storm")]
        onActivated: page.configurationChanged()
    }
    Controls.CheckBox { id: f1; text: qsTr("Drifting sparks"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f2; text: qsTr("Rain and surface ripples"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f3; text: qsTr("Sweeping scarlet beams"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f4; text: qsTr("Tower beacons and light trails"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f5; text: qsTr("Show clock and date"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f6; text: qsTr("Pause on battery below 20%"); onToggled: page.configurationChanged() }
    Controls.CheckBox { id: f7; text: qsTr("Pause behind maximized windows"); onToggled: page.configurationChanged() }
}
