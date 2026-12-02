import QtQuick

Rectangle {
    id: root
    required property var theme
    property bool elevated: true

    color: elevated ? theme.bgCard : theme.bgSubCard
    radius: elevated ? theme.radiusLg : theme.radiusMd
    border.width: 1
    border.color: theme.borderSubtle

    Behavior on color { ColorAnimation { duration: 160 } }
    Behavior on border.color { ColorAnimation { duration: 160 } }

    // Subtle top inner highlight for surface depth
    Rectangle {
        visible: root.elevated
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.topMargin: 1
        anchors.leftMargin: root.radius
        anchors.rightMargin: root.radius
        height: 1
        color: theme.innerHighlight
    }
}
