import QtQuick

Rectangle {
    id: root
    required property var theme
    property string text: ""
    property string variant: "primary" // primary | secondary | danger
    property bool busy: false
    property bool enabledState: true
    property int minHeight: 40

    signal clicked()

    implicitHeight: minHeight
    implicitWidth: labelRow.implicitWidth + 32
    radius: theme.radiusMd
    opacity: enabledState ? 1.0 : 0.55

    color: {
        if (variant === "primary") return "transparent"
        if (variant === "danger") return mouseArea.containsMouse ? theme.danger : theme.dangerTint
        return mouseArea.containsMouse ? theme.bgHover : theme.bgSubCard
    }

    border.width: variant === "primary" ? 0 : 1
    border.color: {
        if (variant === "danger") return theme.danger
        if (variant === "secondary") return mouseArea.containsMouse ? theme.accentBorder : theme.borderStrong
        return "transparent"
    }

    gradient: variant === "primary" ? primaryGrad : null

    Gradient {
        id: primaryGrad
        orientation: Gradient.Horizontal
        GradientStop { position: 0.0; color: mouseArea.pressed ? "#4C1D95" : theme.deepPurple }
        GradientStop { position: 0.65; color: mouseArea.containsMouse ? "#8B5CF6" : theme.electricPurple }
        GradientStop { position: 1.0; color: mouseArea.containsMouse ? "#A78BFA" : "#8B5CF6" }
    }

    scale: mouseArea.pressed && enabledState ? 0.988 : 1.0
    Behavior on scale { NumberAnimation { duration: 90; easing.type: Easing.OutCubic } }
    Behavior on opacity { NumberAnimation { duration: 140 } }

    Row {
        id: labelRow
        anchors.centerIn: parent
        spacing: 8

        Rectangle {
            visible: root.busy
            width: 12
            height: 12
            radius: 6
            anchors.verticalCenter: parent.verticalCenter
            color: "transparent"
            border.width: 2
            border.color: variant === "primary" ? "#FFFFFF" : theme.accentText
            RotationAnimator on rotation {
                from: 0; to: 360; duration: 900
                loops: Animation.Infinite
                running: root.busy
            }
        }

        Text {
            text: root.text
            font.family: theme.fontFamily
            font.pixelSize: 13
            font.weight: Font.DemiBold
            color: {
                if (variant === "primary") return "#FFFFFF"
                if (variant === "danger") return mouseArea.containsMouse ? "#FFFFFF" : theme.danger
                return theme.textPrimary
            }
            anchors.verticalCenter: parent.verticalCenter
        }
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        hoverEnabled: true
        enabled: root.enabledState && !root.busy
        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
        onClicked: root.clicked()
    }
}
