// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

Item {
    id: tile
    required property var model
    required property int index
    required property bool selected
    required property var favoriteIds
    required property bool listView
    required property color accent
    required property bool animate
    required property real glowStrength
    readonly property string title: String(model.display || "")
    readonly property string description: String(model.description || "")
    // Runner matches prefix application IDs with "applications:". A settings
    // module may have a URL but no favorite ID, so never invent an ID for it.
    readonly property string appId: String(model.favoriteId || "").replace(/^applications:/, "")
    readonly property bool pinnable: appId.endsWith(".desktop")
    readonly property bool pinned: pinnable && favoriteIds.indexOf(appId) >= 0
    readonly property bool highlighted: button.hovered || pin.hovered || selected
    readonly property bool compact: height < 103
    signal launch()
    signal togglePin()
    enabled: !model.disabled
    opacity: enabled ? 1 : .47
    AbstractButton {
        id: button
        objectName: "appTile" + tile.index
        anchors.fill: parent
        anchors.margins: tile.listView ? 2 : 4
        focusPolicy: Qt.NoFocus
        hoverEnabled: true
        Accessible.name: tile.title
        Accessible.description: tile.description
        Accessible.focused: tile.selected
        ToolTip.visible: hovered && (tile.description.length > 0 || label.truncated)
        ToolTip.delay: 700
        ToolTip.text: tile.title + (tile.description.length ? "\n" + tile.description : "")
        background: Rectangle {
            radius: tile.listView ? 6 : 9
            color: button.down ? "#5b172e" : tile.selected ? "#451829" : tile.highlighted ? "#322934" : tile.listView ? "transparent" : "#1d1d26"
            border.color: tile.selected ? tile.accent : tile.highlighted ? "#95536c" : tile.listView ? "transparent" : "#32313d"
            Behavior on color {
                enabled: tile.animate
                ColorAnimation { duration: 125 }
            }
            Rectangle {
                anchors.fill: parent
                anchors.margins: 3
                radius: parent.radius - 2
                color: "transparent"
                border.color: "#ffe5ed"
                opacity: tile.selected ? .7 : 0
            }
            Rectangle {
                visible: !tile.listView
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 1
                anchors.horizontalCenter: parent.horizontalCenter
                width: tile.highlighted ? parent.width * .47 : parent.width * .24
                height: 3
                radius: 1.5
                color: "#07070b"
                Behavior on width {
                    enabled: tile.animate
                    NumberAnimation { duration: 165; easing.type: Easing.OutCubic }
                }
                Rectangle {
                    anchors.fill: parent
                    anchors.margins: -2
                    radius: 3
                    color: tile.accent
                    opacity: tile.highlighted ? .42 * tile.glowStrength : .10 * tile.glowStrength
                }
                Rectangle {
                    x: 1
                    width: parent.width - 2
                    height: 1
                    y: 1
                    color: tile.accent
                    opacity: tile.highlighted ? 1 : .42
                }
            }
        }
        contentItem: Item {
            Kirigami.Icon {
                id: icon
                x: tile.listView ? 11 : Math.round((parent.width - width) / 2)
                y: tile.listView ? Math.round((parent.height - height) / 2) : tile.compact ? 6 : Math.round(parent.height * .115)
                width: tile.listView ? 32 : Math.min(parent.width - 34, tile.compact ? 37 : Math.min(56, Math.round(parent.height * .45)))
                height: width
                roundToIconSize: false
                source: tile.model.decoration || "application-x-executable"
                scale: button.down ? .93 : tile.highlighted ? 1.06 : 1
                Behavior on scale {
                    enabled: tile.animate
                    NumberAnimation { duration: 130; easing.type: Easing.OutCubic }
                }
            }
            Text {
                id: label
                x: tile.listView ? 56 : 5
                width: Math.max(0, parent.width - x - (tile.listView ? 38 : 5))
                y: tile.listView ? Math.round((parent.height - height - (sub.visible ? sub.height + 2 : 0)) / 2) : icon.y + icon.height + 4
                height: tile.listView ? 20 : Math.max(0, parent.height - icon.y - icon.height - 9)
                text: tile.title
                color: "#fbf7fb"
                font.pixelSize: tile.listView ? 14 : tile.compact ? 12 : 13
                font.weight: tile.listView ? Font.DemiBold : Font.Medium
                horizontalAlignment: tile.listView ? Text.AlignLeft : Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                textFormat: Text.PlainText
                maximumLineCount: tile.listView ? 1 : 2
                wrapMode: tile.listView ? Text.NoWrap : Text.WordWrap
                elide: Text.ElideRight
            }
            Text {
                id: sub
                visible: tile.listView && text.length > 0 && text !== tile.title
                x: label.x
                y: label.y + label.height + 2
                width: label.width
                text: tile.description
                color: "#c1bccb"
                font.pixelSize: 12
                textFormat: Text.PlainText
                elide: Text.ElideRight
            }
        }
        onClicked: tile.launch()
    }
    ProtocolButton {
        id: pin
        objectName: "appPin" + tile.index
        visible: tile.pinnable && (tile.pinned || tile.highlighted || tile.listView)
        x: parent.width - width - (tile.listView ? 8 : 5)
        y: tile.listView ? Math.round((parent.height - height) / 2) : 5
        width: tile.listView ? 30 : 23
        height: width
        iconSize: tile.listView ? 18 : 15
        focusPolicy: Qt.NoFocus
        animate: tile.animate
        accent: tile.accent
        hint: (tile.pinned ? qsTr("Unpin %1") : qsTr("Pin %1")).arg(tile.title) + "  ·  Ctrl+D"
        iconName: tile.pinned ? "starred" : "non-starred"
        onClicked: tile.togglePin()
    }
}
