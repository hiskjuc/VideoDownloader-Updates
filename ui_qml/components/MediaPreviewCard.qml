import QtQuick
import QtQuick.Layouts

VanoCard {
    id: root
    elevated: false

    property string title: ""
    property string platform: ""
    property string duration: ""
    property string maxRes: ""
    property string thumbnailUrl: ""
    property string brandSymbolUrl: ""
    property string maxResLabel: "Máx."

    implicitHeight: Math.max(82, contentRow.implicitHeight + 22)

    RowLayout {
        id: contentRow
        anchors.fill: parent
        anchors.margins: 11
        spacing: 14

        // Thumbnail or VANO Balanced Ribbon fallback cover
        Rectangle {
            Layout.preferredWidth: 108
            Layout.preferredHeight: 62
            radius: 9
            clip: true
            border.width: 1
            border.color: theme.borderSubtle

            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: "#1E1B4B" }
                GradientStop { position: 0.6; color: theme.deepPurple }
                GradientStop { position: 1.0; color: theme.electricPurple }
            }

            Image {
                anchors.centerIn: parent
                width: 30
                height: 30
                source: root.brandSymbolUrl
                sourceSize.width: 60
                sourceSize.height: 60
                visible: thumbImg.status !== Image.Ready
                opacity: 0.9
            }

            Image {
                id: thumbImg
                anchors.fill: parent
                source: root.thumbnailUrl
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                cache: true
            }

            Rectangle {
                visible: root.duration.length > 0
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: 5
                radius: 4
                color: "#B3000000"
                implicitWidth: durTxt.implicitWidth + 10
                implicitHeight: durTxt.implicitHeight + 4

                Text {
                    id: durTxt
                    anchors.centerIn: parent
                    text: root.duration
                    color: "#FFFFFF"
                    font.family: theme.fontFamily
                    font.pixelSize: 10
                    font.weight: Font.DemiBold
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 5

            RowLayout {
                spacing: 8

                Rectangle {
                    visible: root.platform.length > 0
                    radius: 5
                    color: theme.accentTint
                    border.width: 1
                    border.color: theme.accentBorder
                    implicitWidth: platTxt.implicitWidth + 12
                    implicitHeight: 20

                    Text {
                        id: platTxt
                        anchors.centerIn: parent
                        text: root.platform.toUpperCase()
                        color: theme.accentText
                        font.family: theme.fontFamily
                        font.pixelSize: 10
                        font.weight: Font.Bold
                    }
                }

                Rectangle {
                    visible: root.maxRes.length > 0
                    radius: 5
                    color: theme.bgCard
                    border.width: 1
                    border.color: theme.borderSubtle
                    implicitWidth: resTxt.implicitWidth + 12
                    implicitHeight: 20

                    Text {
                        id: resTxt
                        anchors.centerIn: parent
                        text: root.maxResLabel + " " + root.maxRes
                        color: theme.textSecondary
                        font.family: theme.fontFamily
                        font.pixelSize: 10
                        font.weight: Font.DemiBold
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: root.title
                color: theme.textPrimary
                font.family: theme.fontFamily
                font.pixelSize: 14
                font.weight: Font.DemiBold
                elide: Text.ElideRight
                maximumLineCount: 2
                wrapMode: Text.Wrap
            }
        }
    }
}
