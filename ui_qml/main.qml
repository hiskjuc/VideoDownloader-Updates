import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "theme"
import "components"
import "pages"
import "dialogs"

ApplicationWindow {
    id: win
    visible: true
    width: 820
    height: 640
    minimumWidth: 680
    minimumHeight: 560
    title: "VANO v" + vanoBridge.appVersion
    color: vanoTheme.bgCanvas

    property int activeTab: 0 // 0=Home, 1=Settings, 2=Info

    VanoTheme {
        id: vanoTheme
        isDark: vanoBridge.isDark
    }

    function tr(key) {
        var _rev = vanoBridge.langRev
        return vanoBridge.t(key)
    }

    Connections {
        target: vanoBridge
        function onToastRequested(msg, tone) {
            toastBar.showToast(msg, tone)
        }
        function onUpdateChanged() {
            if (vanoBridge.updateAvailable && !updateDialog.opened) {
                updateDialog.open()
            }
        }
    }

    // Smooth diffused radial ambient illumination (zero hard edges)
    Canvas {
        id: ambientGlow
        anchors.top: parent.top
        anchors.right: parent.right
        width: 440
        height: 260
        opacity: vanoTheme.isDark ? 0.22 : 0.12
        onOpacityChanged: requestPaint()
        onPaint: {
            var ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)
            var grad = ctx.createRadialGradient(width * 0.78, height * 0.12, 10, width * 0.78, height * 0.12, 240)
            grad.addColorStop(0.0, "#7C3AED")
            grad.addColorStop(0.45, "#5B21B6")
            grad.addColorStop(1.0, "transparent")
            ctx.fillStyle = grad
            ctx.fillRect(0, 0, width, height)
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // Compact Sidebar
        Rectangle {
            Layout.fillHeight: true
            Layout.preferredWidth: 66
            color: vanoTheme.bgSidebar

            Behavior on color { ColorAnimation { duration: 160 } }

            Rectangle {
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                anchors.right: parent.right
                width: 1
                color: vanoTheme.borderSubtle
            }

            ColumnLayout {
                anchors.fill: parent
                anchors.topMargin: 16
                anchors.bottomMargin: 16
                spacing: 18

                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    width: 40
                    height: 40
                    radius: 11
                    color: "#14161F"
                    border.width: 1
                    border.color: "#22FFFFFF"

                    Image {
                        anchors.centerIn: parent
                        width: 26
                        height: 26
                        source: vanoBridge.brandSymbolUrl
                        sourceSize.width: 52
                        sourceSize.height: 52
                        smooth: true
                    }
                }

                Column {
                    Layout.alignment: Qt.AlignHCenter
                    spacing: 8

                    Repeater {
                        model: [
                            { idx: 0, icon: "home", key: "nav_home" },
                            { idx: 1, icon: "settings", key: "nav_settings" },
                            { idx: 2, icon: "info", key: "nav_info" }
                        ]

                        delegate: Rectangle {
                            required property var modelData
                            property bool isActive: win.activeTab === modelData.idx
                            width: 42
                            height: 42
                            radius: 11
                            color: isActive ? vanoTheme.electricPurple : (navMa.containsMouse ? vanoTheme.bgHover : "transparent")
                            Behavior on color { ColorAnimation { duration: 140 } }

                            VanoIcon {
                                anchors.centerIn: parent
                                iconName: modelData.icon
                                iconColor: isActive ? "#FFFFFF" : vanoTheme.textMuted
                                iconSize: 19
                            }

                            ToolTip.visible: navMa.containsMouse
                            ToolTip.text: win.tr(modelData.key)
                            ToolTip.delay: 350

                            MouseArea {
                                id: navMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: win.activeTab = modelData.idx
                            }
                        }
                    }
                }

                Item { Layout.fillHeight: true }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    text: vanoBridge.appVersion
                    color: vanoTheme.textMuted
                    font.family: vanoTheme.fontFamily
                    font.pixelSize: 10
                    font.weight: Font.Medium
                }
            }
        }

        // Main Content Column
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.margins: 22
            spacing: 16

            // Top Header (clean, no PoC label)
            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2

                    Text {
                        text: "VANO"
                        color: vanoTheme.textPrimary
                        font.family: vanoTheme.fontFamily
                        font.pixelSize: 19
                        font.weight: Font.Bold
                    }

                    Text {
                        text: win.tr("subtitle")
                        color: vanoTheme.textSecondary
                        font.family: vanoTheme.fontFamily
                        font.pixelSize: 13
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                }

                // Light / Dark Toggle
                Rectangle {
                    radius: 8
                    color: themeMa.containsMouse ? vanoTheme.bgHover : vanoTheme.bgCard
                    border.width: 1
                    border.color: vanoTheme.borderStrong
                    implicitWidth: themeRow.implicitWidth + 18
                    implicitHeight: 32

                    Row {
                        id: themeRow
                        anchors.centerIn: parent
                        spacing: 6

                        VanoIcon {
                            iconName: vanoTheme.isDark ? "sun" : "moon"
                            iconColor: vanoTheme.accentText
                            iconSize: 14
                            anchors.verticalCenter: parent.verticalCenter
                        }

                        Text {
                            text: vanoTheme.isDark ? win.tr("theme_light") : win.tr("theme_dark")
                            color: vanoTheme.textPrimary
                            font.family: vanoTheme.fontFamily
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            anchors.verticalCenter: parent.verticalCenter
                        }
                    }

                    MouseArea {
                        id: themeMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: vanoBridge.toggleTheme()
                    }
                }
            }

            // Active View (Home, Settings, Info)
            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: win.activeTab

                HomePage {
                    theme: vanoTheme
                    bridge: vanoBridge
                }

                SettingsPage {
                    theme: vanoTheme
                    bridge: vanoBridge
                }

                InfoPage {
                    theme: vanoTheme
                    bridge: vanoBridge
                    onOpenLicensesRequested: licensesDialog.open()
                }
            }
        }
    }

    // Floating non-intrusive toast notification
    VanoNotification {
        id: toastBar
        theme: vanoTheme
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 18
        width: Math.min(parent.width - 100, 380)
        z: 50
    }

    // Licenses Dialog
    LicensesDialog {
        id: licensesDialog
        theme: vanoTheme
        bridge: vanoBridge
    }

    // Update Dialog
    UpdateDialog {
        id: updateDialog
        theme: vanoTheme
        bridge: vanoBridge
    }
}
