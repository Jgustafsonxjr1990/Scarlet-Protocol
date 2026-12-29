// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Window
import QtCore
import org.kde.kirigami as Kirigami

FocusScope {
    id: view
    required property var categories
    required property var favoritesModel
    required property var searchModel
    required property var toolsModel
    required property var recentModel
    required property bool historyEnabled
    required property bool searchPending
    required property bool canLock
    required property bool listView
    required property color accent
    required property real glowStrength
    required property bool animate
    property int section: 0
    property int categoryIndex: 0
    property bool choosingCategory: false
    property alias query: search.text
    readonly property bool searching: query.trim().length > 0
    readonly property bool narrow: width < 556
    readonly property bool compact: height < 510
    readonly property int pad: narrow ? 8 : 14
    readonly property var sections: [
        {title: qsTr("Favorites"), icon: "favorites"},
        {title: qsTr("Applications"), icon: "applications-all"},
        {title: qsTr("Tools"), icon: "configure"},
        {title: qsTr("Recent"), icon: "document-open-recent"}
    ]
    readonly property var places: [
        {title: qsTr("Home"), icon: "go-home", location: StandardPaths.HomeLocation},
        {title: qsTr("Downloads"), icon: "folder-download", location: StandardPaths.DownloadLocation},
        {title: qsTr("Documents"), icon: "folder-documents", location: StandardPaths.DocumentsLocation},
        {title: qsTr("Pictures"), icon: "folder-pictures", location: StandardPaths.PicturesLocation}
    ]
    readonly property var activeModel: searching ? (searchPending ? null : searchModel)
        : section === 0 ? favoritesModel
        : section === 2 ? toolsModel
        : section === 3 ? recentModel
        : categories[categoryIndex]?.items || null
    property bool pendingLaunch: false
    signal launchRequested(int index, string appId)
    signal pinRequested(string appId)
    signal moveRequested(int from, int to)
    signal placeRequested(int place)
    signal toggleViewRequested()
    signal lockRequested()
    signal closeRequested()
    signal clearRecentRequested()
    implicitWidth: Math.max(320, Math.min(752, Screen.width - 76))
    implicitHeight: Math.max(300, Math.min(576, Screen.height - 116))

    function begin() {
        pendingLaunch = false
        errorTimer.stop()
        categoryIndex = 0
        setSection(favoritesModel.count ? 0 : 1)
        search.forceActiveFocus()
    }
    function setSection(value) {
        pendingLaunch = false
        choosingCategory = false
        search.clear()
        section = value
        grid.currentIndex = grid.count ? 0 : -1
        grid.positionViewAtBeginning()
    }
    function browseCategories() {
        if (choosingCategory) {
            choosingCategory = false
            grid.forceActiveFocus()
            return
        }
        choosingCategory = true
        categoryList.currentIndex = categoryIndex
        categoryList.forceActiveFocus()
        categoryList.positionViewAtIndex(categoryIndex, ListView.Contain)
    }
    function selectCategory(index) {
        if (index < 0 || index >= categories.length) return
        categoryIndex = index
        choosingCategory = false
        grid.positionViewAtBeginning()
        selectRow(0)
    }
    function activate() {
        if (searchPending) {
            pendingLaunch = true
            return
        }
        const entry = grid.currentTile
        if (entry && entry.enabled)
            launchRequested(entry.index, entry.appId)
    }
    function movePin(delta) {
        if (searching || section !== 0 || grid.currentIndex < 0) return
        const to = grid.currentIndex + delta
        if (to < 0 || to >= grid.count) return
        moveRequested(grid.currentIndex, to)
        grid.currentIndex = to
        grid.forceActiveFocus()
    }
    function togglePin(id) {
        if (!id) return
        const old = grid.currentIndex
        pinRequested(id)
        if (!searching && section === 0 && grid.count)
            grid.currentIndex = Math.max(0, Math.min(old, grid.count - 1))
    }
    function showError(message) {
        status.text = message
        errorTimer.restart()
    }
    function selectRow(index) {
        if (!grid.count) return
        grid.currentIndex = Math.max(0, Math.min(index, grid.count - 1))
        grid.forceActiveFocus()
    }
    onSearchPendingChanged: {
        if (!searchPending && pendingLaunch) {
            pendingLaunch = false
            const requested = query
            Qt.callLater(() => {
                if (visible && searching && query === requested && !searchPending)
                    activate()
            })
        }
    }
    onCategoriesChanged: categoryIndex = 0
    onListViewChanged: Qt.callLater(() => grid.positionViewAtIndex(grid.currentIndex, GridView.Contain))
    component ActionButton: ProtocolButton {
        accent: view.accent
        animate: view.animate
        glowStrength: view.glowStrength
    }
    component Key: Shortcut {
        context: Qt.WindowShortcut
        enabled: view.visible
    }
    Key { sequence: "Ctrl+L"; onActivated: { search.forceActiveFocus(); search.selectAll() } }
    Key { sequence: "Ctrl+1"; onActivated: { view.setSection(0); grid.forceActiveFocus() } }
    Key {
        sequence: "Ctrl+2"
        onActivated: {
            if (view.section === 1 && !view.searching)
                view.browseCategories()
            else {
                view.setSection(1)
                grid.forceActiveFocus()
            }
        }
    }
    Key { sequence: "Ctrl+3"; onActivated: { view.setSection(2); grid.forceActiveFocus() } }
    Key { sequence: "Ctrl+4"; onActivated: { view.setSection(3); grid.forceActiveFocus() } }
    Key { sequence: "Ctrl+G"; onActivated: view.toggleViewRequested() }
    Key { sequence: "Ctrl+D"; onActivated: if (!view.choosingCategory && grid.currentTile?.pinnable) view.togglePin(grid.currentTile.appId) }
    Key { sequence: "Ctrl+Shift+Left"; onActivated: view.movePin(-1) }
    Key { sequence: "Ctrl+Shift+Right"; onActivated: view.movePin(1) }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: "#23212b" }
            GradientStop { position: .34; color: "#16161e" }
            GradientStop { position: 1; color: "#101116" }
        }
    }
    Banner {
        id: banner
        motionEnabled: view.animate
        glowStrength: view.glowStrength
        width: parent.width
        height: view.height < 400 ? 55 : view.compact ? 78 : 100
        accent: view.accent
    }
    TextField {
        id: search
        objectName: "launcherSearch"
        x: view.pad
        y: banner.height + (view.compact ? 8 : 12)
        width: view.width - 2 * x - 82
        height: view.compact ? 37 : 42
        focus: true
        color: "#fff8fa"
        selectedTextColor: "#ffffff"
        selectionColor: "#a30034"
        placeholderTextColor: "#b9b8c7"
        placeholderText: view.narrow ? qsTr("Find apps or settings") : qsTr("Search applications and settings")
        Accessible.name: placeholderText
        leftPadding: 39
        rightPadding: view.narrow || text.length ? 35 : 68
        font.pixelSize: 14
        selectByMouse: true
        background: Rectangle {
            radius: 7
            color: "#0c0c12"
            border.color: search.activeFocus ? view.accent : "#585364"
            Rectangle {
                anchors.fill: parent
                anchors.margins: -2
                radius: parent.radius + 2
                color: "transparent"
                border.width: 2
                border.color: view.accent
                opacity: search.activeFocus ? .21 * view.glowStrength : 0
            }
        }
        Kirigami.Icon {
            x: 12
            anchors.verticalCenter: parent.verticalCenter
            width: 18
            height: width
            source: "edit-find"
        }
        Text {
            visible: !search.text.length && !view.narrow
            anchors.right: parent.right
            anchors.rightMargin: 15
            anchors.verticalCenter: parent.verticalCenter
            text: "Ctrl+L"
            color: "#b1aebb"
            font.pixelSize: 12
        }
        ActionButton {
            visible: search.text.length > 0
            anchors.right: parent.right
            anchors.rightMargin: 3
            anchors.verticalCenter: parent.verticalCenter
            width: 30
            height: 30
            iconName: "edit-clear-locationbar-ltr"
            hint: qsTr("Clear search (Esc)")
            onClicked: { search.clear(); search.forceActiveFocus() }
        }
        onTextChanged: {
            view.pendingLaunch = false
            view.choosingCategory = false
            grid.currentIndex = grid.count ? 0 : -1
            grid.positionViewAtBeginning()
        }
        Keys.onDownPressed: view.selectRow(0)
        Keys.onUpPressed: view.selectRow(grid.count - 1)
        Keys.onReturnPressed: view.activate()
        Keys.onEnterPressed: view.activate()
    }
    Row {
        x: search.x + search.width + 9
        y: search.y
        spacing: 3
        ActionButton {
            objectName: "gridMode"
            width: 35
            height: search.height
            iconName: "view-grid"
            hint: qsTr("Grid view (Ctrl+G)")
            chosen: !view.listView
            onClicked: if (view.listView) view.toggleViewRequested()
        }
        ActionButton {
            objectName: "listMode"
            width: 35
            height: search.height
            iconName: "view-list-details"
            hint: qsTr("List view (Ctrl+G)")
            chosen: view.listView
            onClicked: if (!view.listView) view.toggleViewRequested()
        }
    }

    Item {
        id: body
        y: search.y + search.height + (view.compact ? 8 : 12)
        width: parent.width
        height: footer.y - y - 7
        Item {
            id: sidebar
            x: view.pad
            width: view.narrow ? 40 : 146
            height: parent.height
            readonly property bool shortRail: height < 258
            readonly property int rowHeight: Math.min(40, Math.floor((height - (shortRail ? 15 : 37)) / (shortRail && !view.narrow ? 5 : 8)))
            Column {
                id: links
                width: parent.width
                Repeater {
                    model: view.sections
                    ActionButton {
                        required property int index
                        required property var modelData
                        width: sidebar.width
                        height: sidebar.rowHeight
                        objectName: "section" + index
                        text: modelData.title
                        iconName: modelData.icon
                        chosen: !view.searching && view.section === index
                        showText: !view.narrow
                        leftAligned: true
                        hint: text + "   Ctrl+" + (index + 1)
                        onClicked: view.setSection(index)
                    }
                }
            }
            Rectangle {
                x: 3
                y: links.height + (sidebar.shortRail ? 6 : 11)
                width: parent.width - 6
                height: 1
                color: "#46414f"
            }
            Text {
                visible: !view.narrow && !sidebar.shortRail
                x: 13
                y: links.height + 18
                text: qsTr("PLACES")
                font.pixelSize: 10
                font.weight: Font.DemiBold
                font.letterSpacing: 1.6
                color: "#bfbbca"
            }
            Grid {
                id: folders
                y: links.height + (sidebar.shortRail ? 14 : 37)
                columns: sidebar.shortRail && !view.narrow ? 4 : 1
                Repeater {
                    model: view.places
                    ActionButton {
                        required property int index
                        required property var modelData
                        objectName: "place" + index
                        width: folders.columns === 4 ? 36 : sidebar.width
                        height: sidebar.rowHeight
                        text: modelData.title
                        showText: !view.narrow && !sidebar.shortRail
                        leftAligned: showText
                        showSlit: false
                        iconName: modelData.icon
                        onClicked: view.placeRequested(modelData.location)
                    }
                }
            }
        }
        Rectangle {
            x: sidebar.x + sidebar.width + 10
            width: 1
            height: parent.height
            color: "#3d3947"
        }
        Item {
            id: content
            x: sidebar.x + sidebar.width + 18
            height: parent.height
            width: parent.width - x - view.pad
            Item {
                id: heading
                width: parent.width
                height: view.compact ? 35 : 41
                Text {
                    visible: view.section !== 1 || view.searching
                    x: 6
                    anchors.verticalCenter: parent.verticalCenter
                    width: (clearButton.visible ? clearButton.x : totalLabel.x) - 10
                    text: view.searching ? qsTr("Search results") : view.sections[view.section].title
                    color: "#f8f4f8"
                    font.pixelSize: view.compact ? 16 : 18
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                }
                ActionButton {
                    objectName: "appCategory"
                    visible: view.section === 1 && !view.searching
                    anchors.verticalCenter: parent.verticalCenter
                    x: 4
                    width: Math.min(totalLabel.x - 12, 310)
                    height: heading.height - 3
                    iconName: view.choosingCategory ? "go-previous" : "go-down"
                    text: view.choosingCategory ? qsTr("Choose category") : view.categories[view.categoryIndex]?.label || qsTr("All applications")
                    hint: qsTr("Browse categories (Ctrl+2)")
                    chosen: view.choosingCategory
                    leftAligned: true
                    showSlit: false
                    onClicked: view.browseCategories()
                }
                Text {
                    id: totalLabel
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.right: parent.right
                    anchors.rightMargin: 6
                    text: view.searchPending ? "…" : String(view.choosingCategory ? categoryList.count : grid.count)
                    color: "#d6d1de"
                    font.pixelSize: 13
                    font.weight: Font.Medium
                }
                ActionButton {
                    id: clearButton
                    objectName: "clearRecent"
                    visible: view.section === 3 && !view.searching && grid.count > 0
                    x: totalLabel.x - width - 10
                    anchors.verticalCenter: parent.verticalCenter
                    text: qsTr("Clear recent")
                    showText: !view.narrow
                    iconName: "edit-clear-history"
                    onClicked: view.clearRecentRequested()
                }
            }
            ListView {
                id: categoryList
                visible: view.choosingCategory
                anchors.fill: grid
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                model: view.categories
                onCurrentIndexChanged: if (visible && currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Contain)
                activeFocusOnTab: true
                keyNavigationEnabled: true
                keyNavigationWraps: true
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                delegate: ActionButton {
                    required property int index
                    required property var modelData
                    width: categoryList.width - 16
                    height: 37
                    text: modelData.label
                    leftAligned: true
                    showSlit: false
                    iconName: index === view.categoryIndex ? "dialog-ok" : "go-next"
                    focusPolicy: Qt.NoFocus
                    chosen: categoryList.currentIndex === index
                    onClicked: view.selectCategory(index)
                }
                Keys.onReturnPressed: view.selectCategory(currentIndex)
                Keys.onEnterPressed: view.selectCategory(currentIndex)
                Keys.onSpacePressed: view.selectCategory(currentIndex)
                Keys.onPressed: event => {
                    const step = Math.max(1, Math.floor(height / 37))
                    if (event.key === Qt.Key_Home) currentIndex = 0
                    else if (event.key === Qt.Key_End) currentIndex = categoryList.count - 1
                    else if (event.key === Qt.Key_PageUp) currentIndex = Math.max(0, currentIndex - step)
                    else if (event.key === Qt.Key_PageDown) currentIndex = Math.min(categoryList.count - 1, currentIndex + step)
                    else { event.accepted = false; return }
                    event.accepted = true
                }
            }
            GridView {
                id: grid
                visible: !view.choosingCategory
                objectName: "applicationGrid"
                readonly property AppTile currentTile: currentItem as AppTile
                readonly property int columns: view.listView ? 1 : Math.max(2, Math.floor((width - 14) / 102))
                y: heading.height
                width: parent.width
                height: parent.height - y
                cellWidth: Math.floor((width - 14) / columns)
                cellHeight: view.listView ? 53 : Math.max(88, Math.min(152, Math.floor(height / (height >= 303 && count > columns * 2 ? 3 : 2))))
                clip: true
                keyNavigationEnabled: true
                keyNavigationWraps: true
                activeFocusOnTab: true
                Accessible.name: qsTr("Application results")
                boundsBehavior: Flickable.StopAtBounds
                model: view.activeModel
                onCurrentIndexChanged: if (currentIndex >= 0) positionViewAtIndex(currentIndex, GridView.Contain)
                onCountChanged: if (count > 0 && currentIndex < 0) currentIndex = 0
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                delegate: AppTile {
                    width: grid.cellWidth
                    height: grid.cellHeight
                    accent: view.accent
                    listView: view.listView
                    glowStrength: view.glowStrength
                    animate: view.animate
                    favoriteIds: view.favoritesModel.favorites
                    selected: index === grid.currentIndex && (grid.activeFocus || (view.searching && search.activeFocus))
                    onLaunch: view.launchRequested(index, appId)
                    onTogglePin: view.togglePin(appId)
                }
                Keys.onReturnPressed: view.activate()
                Keys.onEnterPressed: view.activate()
                Keys.onSpacePressed: view.activate()
                Keys.onPressed: event => {
                    const step = grid.columns * Math.max(1, Math.floor(grid.height / grid.cellHeight))
                    if (event.key === Qt.Key_Home) view.selectRow(0)
                    else if (event.key === Qt.Key_End) view.selectRow(grid.count - 1)
                    else if (event.key === Qt.Key_PageUp) view.selectRow(grid.currentIndex - step)
                    else if (event.key === Qt.Key_PageDown) view.selectRow(grid.currentIndex + step)
                    else { event.accepted = false; return }
                    event.accepted = true
                }
            }
            Text {
                anchors.centerIn: grid
                visible: !grid.count && !view.choosingCategory
                width: Math.max(0, grid.width - 30)
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                color: "#c5c1d0"
                font.pixelSize: 14
                text: view.searchPending ? qsTr("Searching…")
                    : view.searching ? qsTr("No matching apps or settings")
                    : view.section === 0 ? qsTr("Choose a star in Applications to pin an app here.")
                    : view.section === 3 ? (view.historyEnabled ? qsTr("Apps you open here will appear in Recent.") : qsTr("Recent history is turned off in the widget settings."))
                    : qsTr("No applications available")
            }
        }
    }
    Item {
        id: footer
        width: parent.width
        height: view.compact ? 42 : 49
        anchors.bottom: parent.bottom
        Rectangle { x: view.pad; width: parent.width - 2 * x; height: 1; color: "#453d4c" }
        AfterglowRail {
            id: rail
            x: view.pad
            anchors.verticalCenter: parent.verticalCenter
            width: view.narrow ? 40 : 64
            height: 26
            motionEnabled: view.animate
            accent: view.accent
            opacity: .55 + .45 * view.glowStrength
        }
        Timer { id: errorTimer; interval: 3200 }
        Text {
            id: status
            visible: errorTimer.running
            x: rail.x + rail.width + 11
            anchors.verticalCenter: parent.verticalCenter
            width: lock.x - x - 6
            font.pixelSize: 12
            color: "#ff8dae"
            elide: Text.ElideRight
        }
        Text {
            visible: !status.visible
            x: status.x
            width: status.width
            anchors.verticalCenter: parent.verticalCenter
            font.pixelSize: 12
            color: "#c5bfd0"
            text: view.choosingCategory ? qsTr("↑↓ Select   ·   Enter Browse   ·   Esc Back")
                : view.narrow ? qsTr("↑↓ Select   ·   Enter Open")
                : view.width < 665 ? qsTr("↑↓ Select    ·    Enter Open    ·    Ctrl+D Pin")
                : qsTr("Ctrl+1–4  Browse     ·     ↑↓  Select     ·     Enter  Open     ·     Ctrl+D  Pin")
            elide: Text.ElideRight
        }
        ActionButton {
            id: lock
            anchors.right: parent.right
            anchors.rightMargin: view.pad
            anchors.verticalCenter: parent.verticalCenter
            text: qsTr("Lock")
            showText: !view.narrow
            iconName: "system-lock-screen"
            enabled: view.canLock
            onClicked: view.lockRequested()
        }
    }
    Key {
        sequence: "Esc"
        onActivated: view.dismiss()
    }
    function dismiss() {
        view.pendingLaunch = false
        if (choosingCategory) {
            choosingCategory = false
            grid.forceActiveFocus()
        } else if (search.text.length) {
            search.clear()
            search.forceActiveFocus()
        } else view.closeRequested()
    }
    Keys.onPressed: event => {
        if (search.activeFocus || (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) return
        if (event.key === Qt.Key_Backspace) {
            search.forceActiveFocus()
            search.remove(Math.max(0, search.text.length - 1), search.text.length)
            event.accepted = true
        } else if (event.text && event.text.charCodeAt(0) >= 32) {
            search.forceActiveFocus()
            search.insert(search.text.length, event.text)
            event.accepted = true
        }
    }
}
