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

    property alias cfg_Speed: speed.currentIndex
    property int cfg_SpeedDefault
    property alias cfg_Glow: glow.value
    property int cfg_GlowDefault
    property alias cfg_Orientation: tilt.currentIndex
    property int cfg_OrientationDefault
    property alias cfg_Position: position.currentIndex
    property int cfg_PositionDefault
    property alias cfg_Texture: texture.checked
    property bool cfg_TextureDefault
    property alias cfg_Dim: dim.value
    property int cfg_DimDefault
    property alias cfg_Clock: clock.checked
    property bool cfg_ClockDefault
    property alias cfg_BatterySaver: saving.checked
    property bool cfg_BatterySaverDefault
    property alias cfg_PauseCovered: pause.checked
    property bool cfg_PauseCoveredDefault
    property alias cfg_ReduceMotion: still.checked
    property bool cfg_ReduceMotionDefault

    C.ComboBox {
        id: speed
        K.FormData.label: qsTr("Motion")
        model: [qsTr("Still"), qsTr("Slow"), qsTr("Standard"), qsTr("Fast")]
        currentIndex: 2
        enabled: !still.checked
        onActivated: page.configurationChanged()
    }
    C.SpinBox {
        id: glow
        K.FormData.label: qsTr("Scarlet glow (%)")
        from: 0; to: 150; stepSize: 5; value: 100
        editable: true
        onValueModified: page.configurationChanged()
    }
    C.ComboBox {
        id: tilt
        K.FormData.label: qsTr("Bevel angle")
        model: [qsTr("Lean right"), qsTr("Lean left"), qsTr("Vertical")]
        onActivated: page.configurationChanged()
    }
    C.ComboBox {
        id: position
        K.FormData.label: qsTr("Placement")
        model: [qsTr("Right"), qsTr("Center"), qsTr("Left")]
        onActivated: page.configurationChanged()
    }
    C.SpinBox {
        id: dim
        K.FormData.label: qsTr("Dim wallpaper (%)")
        from: 0; to: 75; stepSize: 5
        editable: true
        onValueModified: page.configurationChanged()
    }
    C.CheckBox {
        id: texture
        text: qsTr("Brushed satin texture")
        checked: true
        onToggled: page.configurationChanged()
    }
    C.CheckBox {
        id: clock
        text: qsTr("Show time and date")
        onToggled: page.configurationChanged()
    }
    C.CheckBox {
        id: saving
        text: qsTr("Pause on battery below 20%")
        checked: true
        onToggled: page.configurationChanged()
    }
    C.CheckBox {
        id: pause
        text: qsTr("Pause behind maximized windows")
        onToggled: page.configurationChanged()
    }
    C.CheckBox {
        id: still
        text: qsTr("Keep reflections still")
        onToggled: page.configurationChanged()
    }
}
