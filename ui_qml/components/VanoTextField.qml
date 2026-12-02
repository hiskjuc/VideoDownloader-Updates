import QtQuick
import QtQuick.Controls

Rectangle {
    id: root
    required property var theme
    property alias text: input.text
    property string placeholderText: ""
    property bool hasError: false
    property bool readOnlyState: false

    signal submitted()
    signal cleared()

    implicitHeight: 42
    radius: theme.radiusMd
    color: input.activeFocus ? theme.bgInputFocus : theme.bgInput
    border.width: input.activeFocus ? 1.5 : 1
    border.color: {
        if (hasError) return theme.danger
        if (input.activeFocus) return theme.electricPurple
        return theme.borderStrong
    }

    Behavior on border.color { ColorAnimation { duration: 140 } }
    Behavior on color { ColorAnimation { duration: 140 } }

    Row {
        anchors.fill: parent
        anchors.leftMargin: 12
        anchors.rightMargin: 8
        spacing: 8

        VanoIcon {
            iconName: "link"
            iconColor: input.activeFocus ? theme.accentText : theme.textMuted
            iconSize: 16
            anchors.verticalCenter: parent.verticalCenter
        }

        TextInput {
            id: input
            width: parent.width - (clearBtn.visible ? 56 : 28)
            anchors.verticalCenter: parent.verticalCenter
            color: theme.textPrimary
            selectionColor: theme.electricPurple
            selectedTextColor: "#FFFFFF"
            font.family: theme.fontFamily
            font.pixelSize: 13
            clip: true
            readOnly: root.readOnlyState
            selectByMouse: true

            onAccepted: root.submitted()

            Text {
                anchors.fill: parent
                verticalAlignment: Text.AlignVCenter
                text: root.placeholderText
                color: theme.textMuted
                font: input.font
                visible: !input.text && !input.activeFocus
                elide: Text.ElideRight
            }
        }

        Rectangle {
            id: clearBtn
            visible: input.text.length > 0 && !root.readOnlyState
            width: 24
            height: 24
            radius: 6
            anchors.verticalCenter: parent.verticalCenter
            color: clearMa.containsMouse ? theme.bgHover : "transparent"

            VanoIcon {
                anchors.centerIn: parent
                iconName: "close"
                iconColor: theme.textMuted
                iconSize: 13
            }

            MouseArea {
                id: clearMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    input.text = ""
                    root.cleared()
                }
            }
        }
    }
}
