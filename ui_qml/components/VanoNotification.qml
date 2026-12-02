import QtQuick
import QtQuick.Layouts

Rectangle {
    id: root
    required property var theme
    property string message: ""
    property string tone: "info" // info | success | warning | danger
    property bool shown: false

    visible: opacity > 0.01
    opacity: shown ? 1.0 : 0.0
    Behavior on opacity { NumberAnimation { duration: 180 } }

    implicitHeight: row.implicitHeight + 20
    radius: theme.radiusMd
    color: theme.bgCard
    border.width: 1
    border.color: {
        if (tone === "success") return theme.success
        if (tone === "danger") return theme.danger
        if (tone === "warning") return theme.warning
        return theme.accentBorder
    }

    Timer {
        id: autoHide
        interval: 4200
        onTriggered: root.shown = false
    }

    function showToast(msg, t) {
        message = msg
        tone = t || "info"
        shown = true
        autoHide.restart()
    }

    RowLayout {
        id: row
        anchors.fill: parent
        anchors.margins: 10
        spacing: 10

        Rectangle {
            width: 8
            height: 8
            radius: 4
            color: {
                if (root.tone === "success") return theme.success
                if (root.tone === "danger") return theme.danger
                if (root.tone === "warning") return theme.warning
                return theme.accentText
            }
        }

        Text {
            Layout.fillWidth: true
            text: root.message
            color: theme.textPrimary
            font.family: theme.fontFamily
            font.pixelSize: 12
            font.weight: Font.Medium
            wrapMode: Text.Wrap
        }

        Rectangle {
            width: 22
            height: 22
            radius: 6
            color: closeMa.containsMouse ? theme.bgHover : "transparent"

            VanoIcon {
                anchors.centerIn: parent
                iconName: "close"
                iconColor: theme.textMuted
                iconSize: 12
            }

            MouseArea {
                id: closeMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.shown = false
            }
        }
    }
}
