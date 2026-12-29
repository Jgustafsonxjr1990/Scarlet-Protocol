// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page
    property var configDialog
    property var wallpaperConfiguration
    property var parentLayout
    property alias cfg_Intensity: lighting.currentIndex
    property int cfg_IntensityDefault
    signal configurationChanged()
    Controls.ComboBox {
        id: lighting
        Kirigami.FormData.label: qsTr("Lighting")
        model: [qsTr("Still"), qsTr("Slow"), qsTr("Balanced"), qsTr("Vivid")]
        onActivated: page.configurationChanged()
    }
}
