import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Flickable {
    id: root
    required property var theme
    required property var bridge
    signal openLicensesRequested()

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

                // 1. Product Identity Banner (Horizontal Logo + Version Badge)
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: heroRow.implicitHeight + 28

                    RowLayout {
                        id: heroRow
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 14

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 6

                            Image {
                                source: theme.isDark ? bridge.logoHorizontalDarkUrl : bridge.logoHorizontalLightUrl
                                Layout.preferredHeight: 36
                                Layout.preferredWidth: 121
                                fillMode: Image.PreserveAspectFit
                                smooth: true
                                mipmap: true
                            }

                            Text {
                                Layout.fillWidth: true
                                text: root.tr("info_desc")
                                color: theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        VanoBadge {
                            theme: root.theme
                            text: root.tr("info_version").replace("{ver}", bridge.appVersion)
                            tone: "accent"
                        }
                    }
                }

                // 2. Integrated Tools
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: credCol.implicitHeight + 24

                    ColumnLayout {
                        id: credCol
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 8

                        Text {
                            text: root.tr("info_credits_title")
                            color: theme.textPrimary
                            font.family: theme.fontFamily
                            font.pixelSize: 13
                            font.weight: Font.DemiBold
                        }

                        Text {
                            Layout.fillWidth: true
                            text: "• <b>yt-dlp</b> — " + root.tr("info_ytdlp_desc")
                            textFormat: Text.RichText
                            color: theme.textSecondary
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            wrapMode: Text.Wrap
                        }

                        Text {
                            Layout.fillWidth: true
                            text: "• <b>FFmpeg</b> — " + root.tr("info_ffmpeg_desc")
                            textFormat: Text.RichText
                            color: theme.textSecondary
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            wrapMode: Text.Wrap
                        }
                    }
                }

                // 3. Project & Updates
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: projCol.implicitHeight + 24

                    ColumnLayout {
                        id: projCol
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 8

                        Text {
                            text: root.tr("info_project_title")
                            color: theme.textPrimary
                            font.family: theme.fontFamily
                            font.pixelSize: 13
                            font.weight: Font.DemiBold
                        }

                        Text {
                            Layout.fillWidth: true
                            text: root.tr("info_project_desc")
                            color: theme.textSecondary
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            wrapMode: Text.Wrap
                        }

                        Row {
                            spacing: 10
                            VanoButton {
                                theme: root.theme
                                variant: "secondary"
                                minHeight: 34
                                text: root.tr("info_repo_btn")
                                onClicked: bridge.openGithubRepo()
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

                // 4. GPL-3.0-only & Third-Party Notices
                VanoCard {
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: licRow.implicitHeight + 24

                    RowLayout {
                        id: licRow
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            Row {
                                spacing: 8
                                Text {
                                    text: root.tr("info_license_title")
                                    color: theme.textPrimary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 13
                                    font.weight: Font.DemiBold
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                                VanoBadge {
                                    theme: root.theme
                                    text: "GPL-3.0-only"
                                    tone: "neutral"
                                }
                            }
                            Text {
                                Layout.fillWidth: true
                                text: root.tr("info_license_desc")
                                color: theme.textSecondary
                                font.family: theme.fontFamily
                                font.pixelSize: 12
                                wrapMode: Text.Wrap
                            }
                        }

                        VanoButton {
                            theme: root.theme
                            variant: "primary"
                            minHeight: 34
                            text: root.tr("info_licenses_btn")
                            onClicked: root.openLicensesRequested()
                        }
                    }
                }
            }
        }
    }
}
