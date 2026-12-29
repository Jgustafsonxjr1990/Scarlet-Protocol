// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: loom
    required property real seconds

    // Coordinates measured against the exposed red grooves on Socket.png.
    // Inbound and return lines use different lengths and cadences.
    Repeater {
        model: [
            { delay: 1.44, period: 6.4, rate: 231, points:
                [[0,410.5],[117,410.5],[158,410.5,1],[437,410.5],[468,410.5,1],[595,411]] },
            { delay: 3.64, period: 8.3, rate: 217, points:
                [[595,431.5],[468,431.5],[437,431,1],[158,430.5],[117,430,1],[0,430]] },
            { delay: 0.41, period: 7.5, rate: 211, points:
                [[158,393],[437,393],[468,393,1],[601,393]] },
            { delay: 1.01, period: 5.9, rate: 200, points:
                [[475,234],[566,333.5],[600,333.5]] },
            { delay: 3.78, period: 6.8, rate: 225, points:
                [[603,369],[554,369],[477,292.5],[409,292.5]] },
            { delay: 2.37, period: 6.3, rate: 235, points:
                [[0,500],[117,499.5],[158,498,1],[437,497.5],[468,497,1],[504,497],[529,472.5],[594,472.5]] },
            { delay: 4.15, period: 7.2, rate: 212, points:
                [[0,519],[117,519],[158,518,1],[437,517],[468,517,1],[509,517],[534,492.5],[595,492.5]] },
            { delay: 1.78, period: 7.1, rate: 220, points:
                [[594,513.5],[540,513.5],[516,537.5],[468,537.5],[437,537.5,1],[158,538],[117,539,1],[0,540]] },
            { delay: 0.60, period: 5.4, rate: 205, points:
                [[402,652],[455,652],[556,552.5],[601,552.5]] },
            { delay: 4.11, period: 7.0, rate: 211, points:
                [[601,590],[564,590],[468,687],[390,687]] },
            { delay: 5.80, period: 6.45, rate: 196, points:
                [[1587,294],[1555,294],[1495,352.5],[1387,352.5]] },
            { delay: 0.91, period: 5.5, rate: 181, points:
                [[1387,369],[1500,369],[1559,309],[1587,309]] },
            { delay: 2.33, period: 4.5, rate: 203, points:
                [[1587,411],[1545,411],[1512,411.5,1],[1392,411.5]] },
            { delay: 1.08, period: 5.6, rate: 195, points:
                [[1392,431.5],[1512,431.5],[1545,432,1],[1587,432]] },
            { delay: 0.53, period: 5.1, rate: 200, points:
                [[1587,497],[1545,497],[1512,497,1],[1481,497],[1457,473],[1393,473]] },
            { delay: 3.22, period: 5.7, rate: 176, points:
                [[1393,514],[1445,514],[1469,538],[1512,538],[1545,538,1],[1587,538]] },
            { delay: 2.51, period: 5.3, rate: 192, points:
                [[1389,552.5],[1445,552.5],[1545,652.5],[1587,652.5]] },
            { delay: 0.83, period: 6.4, rate: 221, points:
                [[1587,686],[1536,686],[1440,590],[1389,590]] }
        ]
        delegate: LightPipe {
            required property var modelData
            route: modelData
            seconds: loom.seconds
            opacity: 0.86
        }
    }
}
