// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as C
import org.kde.kirigami as K
K.FormLayout {
    id: page
    property var configDialog
    property var wallpaperConfiguration
    property var parentLayout
    signal configurationChanged()
    property alias cfg_Speed: pace.currentIndex
    property int cfg_SpeedDefault
    property alias cfg_Readout: readout.currentIndex
    property int cfg_ReadoutDefault
    property alias cfg_Rails: rails.checked
    property bool cfg_RailsDefault
    property alias cfg_Dial: dial.checked
    property bool cfg_DialDefault
    property alias cfg_Beam: beam.checked
    property bool cfg_BeamDefault
    property alias cfg_BatterySaver: saving.checked
    property bool cfg_BatterySaverDefault
    property alias cfg_PauseCovered: pause.checked
    property bool cfg_PauseCoveredDefault
    C.ComboBox {
        id: pace; K.FormData.label: qsTr("Motion")
        model: [qsTr("Still"),qsTr("Slow"),qsTr("Pulse"),qsTr("Overdrive")]
        onActivated: page.configurationChanged()
    }
    C.ComboBox {
        id: readout; K.FormData.label: qsTr("Readout")
        model: [qsTr("Emblem only"),qsTr("Time and date"),qsTr("CPU and memory")]
        onActivated: page.configurationChanged()
    }
    C.CheckBox { id: rails; text: qsTr("Circuit light trails"); onToggled: page.configurationChanged() }
    C.CheckBox { id: dial; text: qsTr("Rotating light ring"); onToggled: page.configurationChanged() }
    C.CheckBox { id: beam; text: qsTr("Sweeping red line"); onToggled: page.configurationChanged() }
    C.CheckBox { id: saving; text: qsTr("Pause on battery below 20%"); onToggled: page.configurationChanged() }
    C.CheckBox { id: pause; text: qsTr("Pause behind maximized windows"); onToggled: page.configurationChanged() }
}
