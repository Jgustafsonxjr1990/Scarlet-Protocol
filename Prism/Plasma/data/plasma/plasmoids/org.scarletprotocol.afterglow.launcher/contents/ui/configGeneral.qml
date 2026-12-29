// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_animate: motion.checked
    property alias cfg_glowStrength: strength.value
    property alias cfg_accentColor: accent.text
    property alias cfg_rememberRecent: remember.checked
    property alias cfg_listView: list.checked

    // Plasma 6.7 supplies both values and defaults for every General entry.
    property var cfg_favoriteApps
    property var cfg_quickTools
    property var cfg_recentApps
    property var cfg_favoriteAppsDefault
    property var cfg_quickToolsDefault
    property var cfg_recentAppsDefault
    property var cfg_animateDefault
    property var cfg_glowStrengthDefault
    property var cfg_accentColorDefault
    property var cfg_rememberRecentDefault
    property var cfg_listViewDefault

    Kirigami.FormLayout {
        TextField {
            id: accent
            Kirigami.FormData.label: qsTr("Accent color")
            placeholderText: "#ff0051"
            validator: RegularExpressionValidator { regularExpression: /^#[0-9a-fA-F]{6}$/ }
        }
        Slider {
            id: strength
            Kirigami.FormData.label: qsTr("Glow strength")
            from: 0
            to: 100
            stepSize: 1
        }
        CheckBox { id: motion; text: qsTr("Animate the tail lights and button highlights") }
        CheckBox { id: list; text: qsTr("Show applications as a list") }
        CheckBox { id: remember; text: qsTr("Remember my last 12 app launches in this widget") }
        Label {
            Layout.maximumWidth: 370
            wrapMode: Text.WordWrap
            text: qsTr("Afterglow keeps its own favorites. Switch sections with Ctrl+1–4. Use Ctrl+L to search, Ctrl+G to change views and Ctrl+D to pin or unpin. In Favorites, Ctrl+Shift+Left or Right moves a pin.")
        }
    }
}
