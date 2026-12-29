// SPDX-License-Identifier: GPL-2.0-or-later
// Derived from Scarlet Protocol Launcher 9.1.
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCore
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker
import "AppHistory.js" as History

PlasmoidItem {
    id: root
    Plasmoid.icon: Qt.resolvedUrl("../images/start.svg").toString()
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: compactRepresentation
    switchWidth: 0
    switchHeight: 0
    toolTipMainText: qsTr("Afterglow Launcher")
    toolTipSubText: qsTr("Search applications and settings")
    readonly property color accent: /^#[a-f\d]{6}$/i.test(Plasmoid.configuration.accentColor)
                                    ? Plasmoid.configuration.accentColor : "#ff0051"
    readonly property var lockModel: apps.systemFavoritesModel
    property var categories: []
    property var matches: null
    property string completedQuery: ""

    Kicker.RootModel {
        id: apps
        appletInterface: root
        flat: true
        sorted: true
        showAllApps: true
        showAllAppsCategorized: false
        showTopLevelItems: false
        showSeparators: false
        showRecentApps: false
        showRecentDocs: false
        function loadCategories() {
            const list = []
            for (let i = 0; i < count; ++i) {
                const group = modelForRow(i)
                // The root also contains separators and power actions.
                if (group instanceof Kicker.AppsModel)
                    list.push({label: labelForRow(i), items: group})
            }
            root.categories = list
        }
        onRefreshed: loadCategories()
        Component.onCompleted: {
            systemFavoritesModel.favorites = ["lock-screen"]
            loadCategories()
        }
    }

    // These models resolve desktop IDs and skip uninstalled apps. Persist pins
    // per widget, without importing or overwriting Kickoff's activity favorites.
    Kicker.SimpleFavoritesModel { id: pins; favorites: Plasmoid.configuration.favoriteApps }
    Kicker.SimpleFavoritesModel { id: tools; favorites: Plasmoid.configuration.quickTools }
    Kicker.SimpleFavoritesModel { id: recent; favorites: Plasmoid.configuration.recentApps }

    Kicker.RunnerModel {
        id: runner
        appletInterface: root
        favoritesModel: pins
        mergeResults: true
        runners: ["krunner_services", "krunner_systemsettings"]
        onQueryFinished: {
            if (querying) return
            root.matches = query.length && count ? modelForRow(0) : null
            root.completedQuery = query
        }
    }

    onExpandedChanged: isOpen => {
        const launcher = fullRepresentationItem as LauncherView
        if (isOpen && launcher) launcher.begin()
        if (!isOpen) {
            if (launcher) launcher.pendingLaunch = false
            runner.query = ""
            root.completedQuery = ""
            root.matches = null
        }
    }
    compactRepresentation: AbstractButton {
        id: button
        implicitWidth: 36
        implicitHeight: 36
        Layout.minimumWidth: 20
        Layout.minimumHeight: 20
        hoverEnabled: true
        Accessible.name: qsTr("Afterglow application launcher")
        background: Rectangle {
            radius: 6
            color: root.expanded || button.hovered ? "#542038" : "transparent"
            border.color: button.visualFocus ? "#fff0fa" : root.expanded || button.hovered ? root.accent : "transparent"
        }
        contentItem: Image {
            source: "../images/start.svg"
            sourceSize: Qt.size(128, 128)
            fillMode: Image.PreserveAspectFit
            scale: button.down ? .84 : button.hovered ? 1 : .94
            Behavior on scale {
                enabled: Plasmoid.configuration.animate && Kirigami.Units.longDuration > 0
                NumberAnimation { duration: 130; easing.type: Easing.OutCubic }
            }
        }
        onClicked: root.expanded = !root.expanded
    }
    fullRepresentation: LauncherView {
        id: view
        Layout.minimumWidth: Math.min(388, implicitWidth)
        Layout.preferredWidth: implicitWidth
        Layout.maximumWidth: 1000
        Layout.minimumHeight: Math.min(340, implicitHeight)
        Layout.preferredHeight: implicitHeight
        categories: root.categories
        favoritesModel: pins
        searchModel: root.matches
        searchPending: searching && (runner.querying || root.completedQuery !== query.trim())
        toolsModel: tools
        recentModel: recent
        canLock: root.lockModel.count > 0
        historyEnabled: Plasmoid.configuration.rememberRecent
        accent: root.accent
        glowStrength: Plasmoid.configuration.glowStrength / 100
        animate: Plasmoid.configuration.animate && root.expanded && Kirigami.Units.longDuration > 0
        listView: Plasmoid.configuration.listView
        onToggleViewRequested: Plasmoid.configuration.listView = !listView
        onQueryChanged: {
            if (runner.query === query.trim()) return
            root.matches = null
            root.completedQuery = ""
            runner.query = query.trim()
        }
        onLaunchRequested: (index, appId) => {
            if (activeModel && activeModel.trigger(index, "", null)) {
                if (historyEnabled && appId.length)
                    Plasmoid.configuration.recentApps = History.remember(Plasmoid.configuration.recentApps, appId, 12)
                root.expanded = false
            } else {
                showError(qsTr("Could not open this item"))
            }
        }
        onClearRecentRequested: Plasmoid.configuration.recentApps = []
        onPinRequested: appId => {
            if (pins.isFavorite(appId))
                pins.removeFavorite(appId)
            else
                pins.addFavorite(appId)
            Plasmoid.configuration.favoriteApps = pins.favorites
        }
        onMoveRequested: (from, to) => {
            pins.moveRow(from, to)
            Plasmoid.configuration.favoriteApps = pins.favorites
        }
        onPlaceRequested: place => {
            const url = StandardPaths.writableLocation(place)
            if (url.toString().length && Qt.openUrlExternally(url))
                root.expanded = false
            else
                showError(qsTr("Could not open this folder"))
        }
        onLockRequested: {
            if (canLock && root.lockModel.trigger(0, "", null))
                root.expanded = false
            else
                showError(qsTr("Screen locking is unavailable"))
        }
        onCloseRequested: root.expanded = false
        Component.onCompleted: begin()
    }
}
