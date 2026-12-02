import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Popup {
    id: root
    required property var theme
    property string title: ""
    default property alias bodyData: bodyContainer.data

    modal: true
    focus: true
    anchors.centerIn: Overlay.overlay
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    padding: 0

    Overlay.modal: Rectangle {
        color: theme.isDark ? "#99000000" : "#550F172A"
    }

    background: Rectangle {
        radius: theme.radiusLg
        color: theme.bgCard
        border.width: 1
        border.color: theme.borderStrong
    }

    contentItem: ColumnLayout {
        spacing: 0

        // Dialog Header
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 52
            color: "transparent"

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 18
                anchors.rightMargin: 14
                spacing: 10

                Text {
                    Layout.fillWidth: true
                    text: root.title
                    color: theme.textPrimary
                    font.family: theme.fontFamily
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                }

                Rectangle {
                    width: 28
                    height: 28
                    radius: 8
                    color: xMa.containsMouse ? theme.bgHover : "transparent"

                    VanoIcon {
                        anchors.centerIn: parent
                        iconName: "close"
                        iconColor: theme.textMuted
                        iconSize: 14
                    }

                    MouseArea {
                        id: xMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.close()
                    }
                }
            }

            Rectangle {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                height: 1
                color: theme.borderSubtle
            }
        }

        // Body
        Item {
            id: bodyContainer
            Layout.fillWidth: true
            Layout.fillHeight: true
        }
    }
}
