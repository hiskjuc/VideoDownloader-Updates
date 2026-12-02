import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Flickable {
    id: root
    required property var theme
    required property var bridge

    contentWidth: width
    contentHeight: mainCol.implicitHeight + 12
    clip: true
    boundsBehavior: Flickable.StopAtBounds

    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

    function tr(key) {
        var _r = bridge.langRev
        return bridge.t(key)
    }

    ColumnLayout {
        id: mainCol
        width: root.width
        spacing: 14

        VanoCard {
            theme: root.theme
            Layout.fillWidth: true
            implicitHeight: cardCol.implicitHeight + 36

            ColumnLayout {
                id: cardCol
                anchors.fill: parent
                anchors.margins: 18
                spacing: 14

                ColumnLayout {
                    spacing: 2
                    Text {
                        text: root.tr("settings_title")
                        color: theme.textPrimary
                        font.family: theme.fontFamily
                        font.pixelSize: 16
                        font.weight: Font.Bold
                    }
                    Text {
                        text: root.tr("settings_subtitle")
                        color: theme.textSecondary
                        font.family: theme.fontFamily
                        font.pixelSize: 12
                    }
                }

                // 1. Appearance
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: appRow.implicitHeight + 24

                    RowLayout {
                        id: appRow
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2
                            Text {
                                text: root.tr("sec_appearance")
                                color: theme.textPrimary
                                font.family: theme.fontFamily
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                            }
                            Text {
                                Layout.fillWidth: true
                                text: root.tr("sec_appearance_desc")
                                color: theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        Row {
                            spacing: 8
                            VanoButton {
                                theme: root.theme
                                minHeight: 34
                                variant: !bridge.isDark ? "primary" : "secondary"
                                text: root.tr("theme_light")
                                onClicked: bridge.setDark(false)
                            }
                            VanoButton {
                                theme: root.theme
                                minHeight: 34
                                variant: bridge.isDark ? "primary" : "secondary"
                                text: root.tr("theme_dark")
                                onClicked: bridge.setDark(true)
                            }
                        }
                    }
                }

                // 2. Language
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: langRow.implicitHeight + 24

                    RowLayout {
                        id: langRow
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2
                            Text {
                                text: root.tr("sec_language")
                                color: theme.textPrimary
                                font.family: theme.fontFamily
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                            }
                            Text {
                                Layout.fillWidth: true
                                text: root.tr("sec_language_desc")
                                color: theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        VanoComboBox {
                            theme: root.theme
                            Layout.preferredWidth: 210
                            model: bridge.languageOptions
                            textRole: "label"
                            currentIndex: {
                                var opts = bridge.languageOptions
                                for (var i = 0; i < opts.length; i++) {
                                    if (opts[i].id === bridge.languagePref) return i
                                }
                                return 0
                            }
                            onActivated: function(idx) {
                                if (idx >= 0 && idx < bridge.languageOptions.length) {
                                    bridge.setLanguage(bridge.languageOptions[idx].id)
                                }
                            }
                        }
                    }
                }

                // 3. Browser Cookies
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: cookRow.implicitHeight + 24

                    RowLayout {
                        id: cookRow
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2
                            Text {
                                text: root.tr("sec_cookies")
                                color: theme.textPrimary
                                font.family: theme.fontFamily
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                            }
                            Text {
                                Layout.fillWidth: true
                                text: root.tr("sec_cookies_desc")
                                color: theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        VanoComboBox {
                            theme: root.theme
                            Layout.preferredWidth: 210
                            model: bridge.browserOptions
                            textRole: "label"
                            currentIndex: {
                                var opts = bridge.browserOptions
                                for (var i = 0; i < opts.length; i++) {
                                    if (opts[i].id === bridge.preferredBrowser) return i
                                }
                                return 0
                            }
                            onActivated: function(idx) {
                                if (idx >= 0 && idx < bridge.browserOptions.length) {
                                    bridge.setPreferredBrowser(bridge.browserOptions[idx].id)
                                }
                            }
                        }
                    }
                }

                // 4. Updates
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: updRow.implicitHeight + 24

                    RowLayout {
                        id: updRow
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 3
                            Text {
                                text: root.tr("sec_updates")
                                color: theme.textPrimary
                                font.family: theme.fontFamily
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                            }
                            Text {
                                Layout.fillWidth: true
                                text: bridge.updateStatusText.length > 0 ? bridge.updateStatusText : root.tr("sec_updates_desc")
                                color: bridge.updateAvailable ? theme.accentText : theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        VanoButton {
                            theme: root.theme
                            variant: "secondary"
                            minHeight: 34
                            busy: bridge.updateChecking
                            text: bridge.updateChecking ? root.tr("checking_updates") : root.tr("check_updates_btn")
                            onClicked: bridge.checkUpdates()
                        }
                    }
                }
            }
        }
    }
}
