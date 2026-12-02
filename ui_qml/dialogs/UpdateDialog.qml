import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

VanoDialog {
    id: root
    required property var bridge

    width: Math.min(parent ? parent.width - 60 : 520, 540)
    height: Math.min(parent ? parent.height - 60 : 420, 440)
    title: {
        var _r = bridge.langRev
        return bridge.t("update_available_title")
    }

    function tr(key) {
        var _r = bridge.langRev
        return bridge.t(key)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            spacing: 10

            VanoBadge {
                theme: root.theme
                text: "v" + bridge.appVersion + "  →  v" + bridge.updateRemoteVersion
                tone: "accent"
            }

            Text {
                Layout.fillWidth: true
                text: bridge.updateStatusText
                color: theme.textSecondary
                font.family: theme.fontFamily
                font.pixelSize: 12
                elide: Text.ElideRight
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: theme.radiusMd
            color: theme.bgSubCard
            border.width: 1
            border.color: theme.borderSubtle
            clip: true

            ScrollView {
                anchors.fill: parent
                anchors.margins: 10

                TextArea {
                    readOnly: true
                    wrapMode: TextEdit.Wrap
                    text: bridge.updateNotes
                    color: theme.textPrimary
                    font.family: theme.fontFamily
                    font.pixelSize: 12
                    background: null
                }
            }
        }

        VanoProgressBar {
            visible: bridge.updateDownloading
            theme: root.theme
            Layout.fillWidth: true
            value: bridge.updateDownloadPercent
            indeterminate: bridge.updateDownloadPercent <= 0
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 10

            Item { Layout.fillWidth: true }

            VanoButton {
                theme: root.theme
                variant: "secondary"
                minHeight: 34
                text: bridge.updateDownloading ? root.tr("cancel_btn") : root.tr("update_later_btn")
                onClicked: {
                    if (bridge.updateDownloading) {
                        bridge.cancelUpdateDownload()
                    } else {
                        root.close()
                    }
                }
            }

            VanoButton {
                visible: !bridge.updateDownloading
                theme: root.theme
                variant: "primary"
                minHeight: 34
                text: root.tr("update_download_btn")
                onClicked: bridge.startUpdateDownload()
            }
        }
    }
}
