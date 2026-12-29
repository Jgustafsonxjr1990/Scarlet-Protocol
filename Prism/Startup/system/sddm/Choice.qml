// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as Controls
Controls.ComboBox {
    id: cb
    implicitHeight: 46
    leftPadding: 14; rightPadding: 37
    font.family: "Lato"
    font.pixelSize: 16
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    selectTextByMouse: true
    palette.text: "#fff6f9"; palette.buttonText: "#fff6f9"
    palette.highlight: "#a10c3c"; palette.highlightedText: "#ffffff"
    palette.base: "#14131b"; palette.button: "#211c29"; palette.window: "#14131b"
    palette.windowText: "#ffffff"; palette.placeholderText: "#c1b4c7"
    contentItem: Controls.TextField {
        text: cb.editable ? cb.editText : cb.displayText
        enabled: cb.editable
        autoScroll: cb.editable
        selectByMouse: true
        readOnly: !cb.editable || cb.down
        inputMethodHints: Qt.ImhNoPredictiveText | Qt.ImhNoAutoUppercase
        color: "#fff6f9"; selectionColor: "#a10c3c"; selectedTextColor: "#ffffff"
        font: cb.font
        padding: 0
        verticalAlignment: Text.AlignVCenter
        background: null
    }
    background: Rectangle {
        radius: 5
        color: cb.hovered ? "#f3282230" : "#ed101116"
        border.color: cb.activeFocus || cb.visualFocus || cb.popup.visible ? "#ff426f" : "#63515b"
        border.width: cb.visualFocus ? 2 : 1
    }
    indicator: Item {
        x: cb.width-width-15; y: (cb.height-height)/2; width: 12; height: 8
        visible: cb.count > 0
        rotation: cb.popup.visible ? 180 : 0
        Rectangle { x: 0; y: 3; width: 8; height: 2; rotation: 45; color: "#ff7997"; antialiasing: true }
        Rectangle { x: 5; y: 3; width: 8; height: 2; rotation: -45; color: "#ff7997"; antialiasing: true }
    }
    popup: Controls.Popup {
        y: cb.height + 5
        width: cb.width
        implicitHeight: Math.min(252, choices.contentHeight+8)
        padding: 4
        margins: 8
        contentItem: ListView {
            id: choices
            clip: true
            implicitHeight: contentHeight
            model: cb.popup.visible ? cb.delegateModel : null
            currentIndex: cb.highlightedIndex
            highlightMoveDuration: 0
            Controls.ScrollIndicator.vertical: Controls.ScrollIndicator { }
        }
        background: Rectangle { color: "#17141f"; radius: 7; border.color: "#bf365e" }
    }
    delegate: Controls.ItemDelegate {
        id: entry
        required property int index
        width: cb.width-8
        height: 39
        highlighted: cb.highlightedIndex === index
        text: cb.textAt(index)
        contentItem: Text {
            text: entry.text
            elide: Text.ElideRight
            color: "#fff8ff"; font: cb.font; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle { radius: 5; color: entry.highlighted || entry.hovered ? "#931138" : "transparent" }
    }
}
