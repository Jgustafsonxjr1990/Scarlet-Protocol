// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
Item {
    id: grid
    property bool viaduct: false
    property bool beams: true
    property bool signs: true
    property bool traffic: true
    // Searchlight housings are registered to the transmission decks on each skyline.
    Repeater {
        model: !grid.beams ? [] : grid.viaduct ?
            [[634,381,-74,-38,5880,606],[987,177,-137,-104,3470,560],[553,165,-57,-91,5270,380],[1436,393,-48,-73,6030,420]] :
            [[188,481,-109,-56,5230,620],[647,475,-52,-115,6980,750],[1222,256,-136,-61,4970,570],[1444,388,-65,-112,5700,685],[1031,349,-126,-148,7290,714]]
        delegate: Searchlight {
            required property var modelData
            x: modelData[0]; y: modelData[1]; low: modelData[2]; high: modelData[3]
            travel: modelData[4]; extent: modelData[5]; spread: 168
        }
    }
    Repeater {
        model: !grid.signs ? [] : grid.viaduct ?
            [[542,77],[551,79],[571,164],[888,45],[985,178],[1483,117],[1023,568],[1567,585],[1368,584],[1367,365],[552,505],[648,580]] :
            [[149,449],[172,466],[207,469],[310,483],[580,515],[637,464],[892,493],[960,454],[1008,368],[1030,348],[1071,305],[1166,267],[1207,234],[1242,234],[1263,254],[1335,395],[1428,332],[1547,410]]
        delegate: Item {
            required property var modelData
            required property int index
            id: pin
            x: modelData[0]; y: modelData[1]; opacity: .12
            Image { source: "glow.svg"; anchors.centerIn: parent; width: 34; height: 31 }
            Rectangle { width: 2.35; height: 2.35; radius: 1.2; anchors.centerIn: parent; color: "#ffe3cb" }
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                PauseAnimation { duration: 210+((pin.index*923)%2011) }
                NumberAnimation { from: .12; to: .99; duration: 136 }
                NumberAnimation { to: .12; duration: 590 }
                PauseAnimation { duration: 1200 }
            }
        }
    }
    Repeater {
        model: !grid.signs ? [] : grid.viaduct ? [[1222,329],[1264,323],[1306,317]] : [[1209,408],[1218.5,408],[1228,408]]
        delegate: Item {
            required property int index
            required property var modelData
            id: slit
            x: modelData[0]; y: modelData[1]
            rotation: grid.viaduct ? 29:25
            Image { anchors.centerIn: parent; source: "glow.svg"; width: grid.viaduct?54:27; height: grid.viaduct?190:79; opacity: .86 }
            Rectangle { anchors.centerIn: parent; width: grid.viaduct?6:1.7; height: grid.viaduct?108:45; color: "#ffe4bd" }
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                PauseAnimation { duration: slit.index*340 }
                NumberAnimation { from: .15; to: 1; duration: 435 }
                NumberAnimation { to: .09; duration: 1280 }
                PauseAnimation { duration: 1540+(2-slit.index)*340 }
            }
        }
    }
    Item {
        x: grid.viaduct ? 423:0; y: grid.viaduct ? 582:701
        width: grid.viaduct?1184:1586; height: 105
        rotation: grid.viaduct?3.02:0
        transformOrigin: Item.TopLeft
        visible: grid.traffic
        Item {
            y: -96; width: parent.width; height: 108; clip: true
            Repeater {
                model: 4
                delegate: Item {
                    id: express
                    required property int index
                    property real dest: grid.viaduct?1180:1586
                    y: 94-index*1.6
                    Image { width: 340; height: 26; x: -340; y: -13; source: "beam.svg"; mirror: true }
                    Image { anchors.centerIn: parent; width: 134; height: 30; source: "glow.svg" }
                    Rectangle { x: -26; y: -1.4; width: 31; height: 2.8; color: "#fff1e5"; radius: 1.4 }
                    XAnimator on x {
                        from: -1030+express.index*535; to: express.dest+2094+express.index*535
                        loops: Animation.Infinite; duration: 7100+express.index*680
                    }
                }
            }
        }
    }
}
