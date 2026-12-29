// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import org.kde.ksysguard.sensors as Sensors
Item {
    id: meter
    width: 236; height: 50
    Repeater {
        model: ["cpu/all/usage", "memory/physical/usedPercent"]
        delegate: Item {
            id: block
            required property int index
            required property string modelData
            width: 102; height: 47; x: index*134
            Sensors.Sensor {
                id: sensor
                sensorId: block.modelData
                enabled: meter.visible
            }
            readonly property bool valid: sensor.status === Sensors.Sensor.Ready && sensor.value!=null && isFinite(Number(sensor.value))
            readonly property real level: valid ? Math.max(0,Math.min(100,Number(sensor.value))) : 0
            Text { text: block.index===0?"CPU":"RAM"; font.pixelSize: 13; font.family: "Lato"; font.letterSpacing: 1.5; color: "#ff6980"; y:6 }
            Text { text: block.valid ? Math.round(block.level)+"%" : "—"; font.pixelSize: 20; color: "#ff5673"; font.family: "Fira Code"; anchors.right: parent.right }
            Rectangle {
                y: 31; width: parent.width; height: 4; color: "#492d36"
                Rectangle { height: 4; width: parent.width*block.level/100; color: "#ff3034" }
            }
        }
    }
}
