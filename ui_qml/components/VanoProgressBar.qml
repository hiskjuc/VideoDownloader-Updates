import QtQuick

Rectangle {
    id: root
    required property var theme
    property real value: 0.0 // 0..100
    property bool indeterminate: false

    implicitHeight: 9
    radius: 5
    color: theme.borderSubtle
    clip: true

    Rectangle {
        id: fillBar
        visible: !root.indeterminate
        height: parent.height
        radius: parent.radius
        width: Math.max(0, Math.min(parent.width, parent.width * (root.value / 100.0)))

        Behavior on width {
            NumberAnimation { duration: 200; easing.type: Easing.OutCubic }
        }

        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: theme.deepPurple }
            GradientStop { position: 0.6; color: theme.electricPurple }
            GradientStop { position: 1.0; color: theme.softLavender }
        }
    }

    Rectangle {
        id: indBar
        visible: root.indeterminate
        height: parent.height
        width: parent.width * 0.32
        radius: parent.radius

        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "transparent" }
            GradientStop { position: 0.5; color: theme.electricPurple }
            GradientStop { position: 1.0; color: "transparent" }
        }

        SequentialAnimation on x {
            running: root.indeterminate
            loops: Animation.Infinite
            NumberAnimation { from: -indBar.width; to: root.width; duration: 1150; easing.type: Easing.InOutQuad }
        }
    }
}
