import QtQuick

Item {
    id: root
    required property var theme
    property bool checked: false
    property bool enabledState: true
    signal toggled(bool newState)

    implicitWidth: 42
    implicitHeight: 24
    opacity: enabledState ? 1.0 : 0.5

    Rectangle {
        anchors.fill: parent
        radius: 12
        color: root.checked ? theme.electricPurple : theme.bgInput
        border.width: 1
        border.color: root.checked ? theme.electricPurple : theme.borderStrong
        Behavior on color { ColorAnimation { duration: 140 } }

        Rectangle {
            width: 18
            height: 18
            radius: 9
            y: 3
            x: root.checked ? parent.width - width - 3 : 3
            color: "#FFFFFF"
            Behavior on x { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
        }
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.enabledState
        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
        onClicked: root.toggled(!root.checked)
    }
}
