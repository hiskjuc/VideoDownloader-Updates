import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

VanoDialog {
    id: root
    required property var bridge

    width: Math.min(parent ? parent.width - 60 : 660, 680)
    height: Math.min(parent ? parent.height - 60 : 500, 520)
    title: {
        var _r = bridge.langRev
        return bridge.t("licenses_dialog_title")
    }

    property int selectedDocIndex: 0

    onOpened: {
        selectedDocIndex = 0
        docTextArea.text = bridge.readLicenseDoc(0)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 12

        VanoComboBox {
            id: docCombo
            theme: root.theme
            Layout.fillWidth: true
            model: bridge.licenseDocs
            textRole: "label"
            currentIndex: root.selectedDocIndex
            onActivated: function(idx) {
                root.selectedDocIndex = idx
                docTextArea.text = bridge.readLicenseDoc(idx)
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
                    id: docTextArea
                    readOnly: true
                    wrapMode: TextEdit.Wrap
                    selectByMouse: true
                    color: theme.textPrimary
                    font.family: "Consolas, Cascadia Mono, monospace"
                    font.pixelSize: 11
                    background: null
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true

            VanoButton {
                theme: root.theme
                variant: "secondary"
                minHeight: 34
                text: {
                    var _r = bridge.langRev
                    return bridge.t("open_licenses_folder")
                }
                onClicked: bridge.openLicensesFolder()
            }

            Item { Layout.fillWidth: true }

            VanoButton {
                theme: root.theme
                variant: "primary"
                minHeight: 34
                text: {
                    var _r = bridge.langRev
                    return bridge.t("close_btn")
                }
                onClicked: root.close()
            }
        }
    }
}
