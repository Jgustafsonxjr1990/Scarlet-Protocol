// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls.Basic as C
import org.kde.plasma.private.keyboardindicator as Keyboard

Rectangle {
    id: root
    width: 1600; height: 1000; color: "#0c0c10"
    property bool busy: false
    property bool error: false
    property bool play: String(config.Motion).toLowerCase() !== "false"
    property date now: new Date()
    readonly property real margin: Math.round(Math.max(22,Math.min(144,width*.071)))
    property bool keyboardRequested: false
    readonly property bool showingKeys: keyboardRequested && Qt.inputMethod.visible
    readonly property bool tiny: height < 676 || width < 1000 || showingKeys
    readonly property bool narrow: width < 1000
    readonly property string username: account.editText.trim()
    readonly property bool valid: username.length > 0 && session.currentIndex >= 0 && session.currentIndex < session.count
    property string powerRequest: ""
    function submit() {
        if (busy || !valid || confirm.visible) return
        busy = true
        error = false
        sddm.login(username, secret.text, session.currentIndex)
        secret.clear()
    }
    function promptPower(command) {
        if (busy) return
        powerRequest=command
        confirm.open()
        back.forceActiveFocus()
    }
    Connections {
        target: sddm
        function onLoginSucceeded() { secret.clear(); root.busy=true }
        function onLoginFailed() {
            secret.clear()
            root.busy=false
            root.error=true
            secret.forceActiveFocus()
        }
    }
    Keyboard.KeyState { id: caps; key: Qt.Key_CapsLock }
    Timer { interval: 5000; repeat: true; running: root.visible; onTriggered: root.now=new Date() }
    BlackGlass { id: glass; anchors.fill: parent; intensity: 2; playing: root.play && !root.busy }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop {position: 0; color: "#f60e0f14" }
            GradientStop {position: .29; color: "#cd0c0d13" }
            GradientStop {position: .63; color: root.narrow ? "#aa0b0813" : "#180a0812" }
            GradientStop {position: 1; color: "#0a0c0b12" }
        }
    }
    Rectangle {
        width: parent.width; height: parent.height*.22; anchors.bottom: parent.bottom
        gradient: Gradient {
            GradientStop {position: 0; color: "#0008070e"}
            GradientStop {position: 1; color: "#f207070c"}
        }
    }
    Loader {
        id: keys
        z: 20
        width: Math.min(root.width, root.height * 1.31)
        x: Math.round((root.width-width)/2)
        y: root.height - height
        source: "Keys.qml"
        visible: root.showingKeys && status === Loader.Ready && item.active
    }
    ScarletRim { strength: .62 }
    Signature {
        id: brand
        x: root.margin; y: root.tiny ? 12 : Math.max(22,root.height*.055)
        compact: root.tiny
    }
    MachinedButton {
        anchors.verticalCenter: brand.verticalCenter; anchors.right: parent.right; anchors.rightMargin: root.margin
        text: root.showingKeys ? qsTr("Hide keyboard") : root.play ? qsTr("Pause motion") : qsTr("Resume motion")
        onClicked: { if (root.showingKeys) { root.keyboardRequested=false; Qt.inputMethod.hide() } else root.play=!root.play }
        height: root.tiny ? 31 : 36
    }
    Item {
        id: form
        x: root.margin; width: Math.max(250,Math.min(398,root.width*.36+16,root.width-root.margin*2))
        height: root.tiny ? 273 : 414
        transformOrigin: Item.TopLeft
        scale: root.showingKeys ? Math.min(1, Math.max(.56, (root.height - Math.max(keys.height, Qt.inputMethod.keyboardRectangle.height)-58)/height)) : 1
        y: root.showingKeys ? 46 : Math.round(Math.max(brand.y+brand.height+8,(root.height-height)*.47))
        Text {
            id: time
            x: -3; y: 0
            text: Qt.formatTime(root.now,"HH:mm")
            font.family: "Lato"; font.pixelSize: root.tiny ? 38 : 87
            font.weight: Font.Light; color: "#fff7fa"
        }
        Text {
            x: root.tiny ? 132 : 2; y: root.tiny ? 17 : 102
            text: Qt.formatDate(root.now,root.tiny ? "ddd, d MMM" : "dddd, d MMMM")
            font.family: "Lato"; font.pixelSize: root.tiny ? 15 : 19
            font.weight: Font.Medium; color: "#ffa6ba"
        }
        AfterglowRail {
            id: rail
            y: 150; width: form.width; height: 17; visible: !root.tiny
            motionEnabled: root.play && !root.busy; base: "#111116"; accent: "#ff0051"
        }
        Text {
            y: root.tiny ? 57 : 194
            font.family: "Lato"; font.weight: Font.Bold; font.pixelSize: 13; font.letterSpacing: 1.3
            text: qsTr("ACCOUNT"); color: "#ff819f"
        }
        Choice {
            id: account
            objectName: "account"
            y: root.tiny ? 80 : 219; width: parent.width; height: root.tiny ? 40 : 48
            textRole: "name"; model: userModel; editable: true
            currentIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
            enabled: !root.busy
            Accessible.name: qsTr("User name")
            onEditTextChanged: { if (secret) secret.clear(); root.error=false }
            onActivated: secret.forceActiveFocus()
            onAccepted: secret.forceActiveFocus()
            KeyNavigation.tab: secret
            Keys.onReturnPressed: secret.forceActiveFocus()
            Keys.onEnterPressed: secret.forceActiveFocus()
        }
        C.TextField {
            id: secret
            objectName: "password"
            width: parent.width; height: root.tiny ? 40 : 48
            y: account.y+account.height+12
            Accessible.name: qsTr("Password")
            leftPadding: 14; rightPadding: reveal.width+14; selectByMouse: true
            placeholderText: qsTr("Password"); placeholderTextColor: "#c0b6c7"
            passwordMaskDelay: 0
            echoMode: reveal.down ? TextInput.Normal : TextInput.Password
            inputMethodHints: Qt.ImhSensitiveData | Qt.ImhNoPredictiveText | Qt.ImhNoAutoUppercase
            color: "#fff6fc"; font.family: "Lato"; font.pixelSize: 16
            selectionColor: "#970735"; selectedTextColor: "#ffffff"
            enabled: !root.busy
            background: Rectangle {
                radius: 5; color: "#ed101116"
                border.width: secret.activeFocus ? 2 : 1
                border.color: root.error ? "#ff4762" : secret.activeFocus ? "#ff2863" : "#63515b"
            }
            onAccepted: root.submit()
            onTextEdited: root.error=false
            Keys.onEscapePressed: { clear(); root.error=false }
            KeyNavigation.tab: enter
            C.Button {
                id: reveal
                width: 100; height: parent.height-8
                anchors.right: parent.right; anchors.rightMargin: 6; anchors.verticalCenter: parent.verticalCenter
                text: qsTr("Hold")
                Accessible.name: qsTr("Hold to reveal password")
                enabled: secret.length > 0
                hoverEnabled: true
                contentItem: Text {
                    text: reveal.down ? qsTr("Release to hide") : qsTr("Hold to show")
                    horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                    color: reveal.down || reveal.hovered ? "#fff" : "#f1a2bb"; font.pixelSize: 12
                }
                background: Rectangle { radius: 4; color: reveal.down || reveal.visualFocus ? "#96113a" : "transparent" }
            }
        }
        MachinedButton {
            id: enter
            primary: true; enabled: root.valid && !root.busy
            width: parent.width; height: root.tiny ? 42 : 50
            y: secret.y+secret.height+14
            text: root.busy ? qsTr("Signing in…") : qsTr("Sign in")
            onClicked: root.submit()
            Keys.onReturnPressed: root.submit()
            KeyNavigation.tab: session
        }
        Text {
            width: parent.width; wrapMode: Text.WordWrap; y: enter.y+enter.height+9
            text: root.error ? qsTr("Sign-in failed. Check your user name and password.") :
                  session.count === 0 ? qsTr("No desktop sessions are available.") : caps.locked ? qsTr("Caps Lock is on") : ""
            color: "#ffacbe"; font.pixelSize: 14; font.weight: Font.DemiBold
            Accessible.role: Accessible.AlertMessage; Accessible.name: text
        }
    }
    Row {
        id: choices; objectName: "choices"
        visible: !root.showingKeys
        anchors.left: parent.left; anchors.leftMargin: root.margin
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.narrow ? 64 : Math.max(24,root.height*.05)
        spacing: 10
        Choice {
            id: session; objectName: "session"
            textRole: "name"; model: sessionModel; enabled: !root.busy
            width: Math.max(170,Math.min(260,root.width*.29)); height: 39
            currentIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
            Accessible.name: qsTr("Desktop session")
        }
        MachinedButton {
            text: qsTr("Keyboard")
            visible: keys.status === Loader.Ready && root.width > 430
            focusPolicy: Qt.NoFocus
            onClicked: { root.keyboardRequested=true; if (!account.activeFocus) secret.forceActiveFocus(); Qt.inputMethod.show() }
        }
        Choice {
            id: layout
            model: keyboard.layouts; textRole: "longName"
            currentIndex: keyboard.currentLayout
            width: root.width<1100?134:186; height: 39
            visible: count > 1; enabled: !root.busy
            onActivated: index => keyboard.currentLayout=index
            Accessible.name: qsTr("Keyboard layout")
        }
    }
    Row {
        id: power; objectName: "power"
        visible: !root.showingKeys
        anchors.right: parent.right; anchors.rightMargin: root.margin
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.narrow ? 12 : Math.max(24,root.height*.05)
        spacing: 8
        enabled: !root.busy
        MachinedButton { visible: sddm.canSuspend; text: qsTr("Sleep"); onClicked: sddm.suspend() }
        MachinedButton { visible: sddm.canReboot; text: qsTr("Restart"); onClicked: root.promptPower("restart") }
        MachinedButton { visible: sddm.canPowerOff; text: qsTr("Shut down"); onClicked: root.promptPower("off") }
    }
    C.Popup {
        id: confirm; objectName: "confirm"
        anchors.centerIn: parent
        modal: true; focus: true
        padding: 24; width: Math.min(360,root.width-32); height: 152
        background: Rectangle { color: "#14131b"; border.color: "#f9406d"; radius: 12 }
        contentItem: Column {
            spacing: 22
            Text {
                text: root.powerRequest==="restart" ? qsTr("Restart the computer?") : qsTr("Shut down the computer?")
                color: "#fff3f7"; font.pixelSize: 19; font.weight: Font.DemiBold
            }
            Row {
                spacing: 12
                MachinedButton { id: back; text: qsTr("Cancel"); height: 44; onClicked: confirm.close() }
                MachinedButton {
                    text: root.powerRequest==="restart" ? qsTr("Restart") : qsTr("Shut down")
                    primary: true; height: 44
                    onClicked: { confirm.close(); if (root.powerRequest==="restart") sddm.reboot(); else sddm.powerOff() }
                }
            }
        }
    }
    Component.onCompleted: {
        if (userModel.lastUser && !account.editText) account.editText = userModel.lastUser
        Qt.callLater(function() {
            if (username.length) secret.forceActiveFocus()
            else account.forceActiveFocus()
        })
    }
}
