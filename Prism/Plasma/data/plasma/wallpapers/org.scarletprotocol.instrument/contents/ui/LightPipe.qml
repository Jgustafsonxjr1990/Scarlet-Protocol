// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

// A pulse travels at constant speed around bends, including the covered
// distance beneath each clamp. The third coordinate marks a hidden segment.
Item {
    id: pipe
    required property real seconds
    required property var route
    readonly property var geometry: {
        const parts = []
        const points = route.points
        let travelled = 0
        for (let i = 1; i < points.length; ++i) {
            const a = points[i - 1]
            const b = points[i]
            const dx = b[0] - a[0]
            const dy = b[1] - a[1]
            const length = Math.sqrt(dx * dx + dy * dy)
            if (!b[2]) {
                parts.push({ x: a[0], y: a[1], length: length, offset: travelled,
                             angle: Math.atan2(dy, dx) * 180 / Math.PI })
            }
            travelled += length
        }
        return parts
    }
    readonly property real leadingEdge: ((seconds + route.delay) % route.period) * route.rate
    Repeater {
        model: pipe.geometry
        delegate: Item {
            id: section
            required property var modelData
            readonly property real slide: pipe.leadingEdge - modelData.offset
            x: modelData.x
            y: modelData.y - height / 2
            width: modelData.length
            height: 26
            transformOrigin: Item.Left
            rotation: modelData.angle
            clip: true
            visible: slide > 0 && slide < width + 144
            Image {
                source: "filament.svg"
                width: 144
                height: 26
                sourceSize: Qt.size(288, 52)
                x: section.slide - width
            }
        }
    }
}
