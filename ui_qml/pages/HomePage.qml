import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Flickable {
    id: root
    required property var theme
    required property var bridge

    contentWidth: width
    contentHeight: mainCol.implicitHeight + 8
    clip: true
    boundsBehavior: Flickable.StopAtBounds

    ScrollBar.vertical: ScrollBar {
        policy: ScrollBar.AsNeeded
    }

    function tr(key) {
        // Bind to bridge.langRev so every string updates live on language switch
        var _rev = bridge.langRev
        return bridge.t(key)
    }

    readonly property bool isBusy: bridge.downloadState === "preparing" || bridge.downloadState === "downloading"
    readonly property bool isAnalyzing: bridge.downloadState === "analyzing"
    readonly property bool compactGrid: width < 640

    ColumnLayout {
        id: mainCol
        width: root.width
        spacing: 14

        // Primary Workspace Card
        VanoCard {
            theme: root.theme
            Layout.fillWidth: true
            implicitHeight: cardCol.implicitHeight + 36

            ColumnLayout {
                id: cardCol
                anchors.fill: parent
                anchors.margins: 18
                spacing: 14

                // 1. URL Header + Input Row
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 6

                    RowLayout {
                        Layout.fillWidth: true

                        Text {
                            text: root.tr("url_label")
                            color: theme.textSecondary
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            font.weight: Font.DemiBold
                        }

                        Item { Layout.fillWidth: true }

                        Text {
                            visible: root.width >= 560
                            text: root.tr("url_hint")
                            color: theme.textMuted
                            font.family: theme.fontFamily
                            font.pixelSize: 11
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 10

                        VanoTextField {
                            id: urlField
                            theme: root.theme
                            Layout.fillWidth: true
                            text: bridge.url
                            placeholderText: root.tr("url_placeholder")
                            hasError: bridge.downloadState === "error" && bridge.errorMessage.length > 0
                            readOnlyState: root.isBusy || root.isAnalyzing
                            onTextChanged: bridge.setUrl(text)
                            onSubmitted: bridge.analyzeUrl()
                            onCleared: bridge.setUrl("")
                        }

                        VanoButton {
                            theme: root.theme
                            text: root.isAnalyzing ? root.tr("inspecting_btn") : root.tr("inspect_btn")
                            variant: bridge.hasMedia ? "secondary" : "primary"
                            busy: root.isAnalyzing
                            enabledState: !root.isBusy && !root.isAnalyzing
                            minHeight: 42
                            onClicked: bridge.analyzeUrl()
                        }
                    }

                    // Inline validation / error banner
                    Rectangle {
                        visible: bridge.errorMessage.length > 0
                        Layout.fillWidth: true
                        implicitHeight: errTxt.implicitHeight + 14
                        radius: theme.radiusSm
                        color: theme.dangerTint
                        border.width: 1
                        border.color: theme.danger

                        Text {
                            id: errTxt
                            anchors.fill: parent
                            anchors.margins: 7
                            text: bridge.errorMessage
                            color: theme.danger
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            wrapMode: Text.Wrap
                        }
                    }
                }

                // 2. Empty State (before URL analysis)
                VanoCard {
                    visible: !bridge.hasMedia && !root.isAnalyzing
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: emptyCol.implicitHeight + 44

                    ColumnLayout {
                        id: emptyCol
                        anchors.centerIn: parent
                        width: Math.min(parent.width - 36, 420)
                        spacing: 10

                        Rectangle {
                            Layout.alignment: Qt.AlignHCenter
                            width: 44
                            height: 44
                            radius: 12
                            color: theme.accentTint
                            border.width: 1
                            border.color: theme.accentBorder

                            VanoIcon {
                                anchors.centerIn: parent
                                iconName: "download"
                                iconColor: theme.accentText
                                iconSize: 20
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            horizontalAlignment: Text.AlignHCenter
                            text: root.tr("empty_title")
                            color: theme.textPrimary
                            font.family: theme.fontFamily
                            font.pixelSize: 14
                            font.weight: Font.DemiBold
                        }

                        Text {
                            Layout.fillWidth: true
                            horizontalAlignment: Text.AlignHCenter
                            text: root.tr("empty_desc")
                            color: theme.textSecondary
                            font.family: theme.fontFamily
                            font.pixelSize: 12
                            wrapMode: Text.Wrap
                            lineHeight: 1.35
                        }
                    }
                }

                // 2b. Analyzing State
                VanoCard {
                    visible: root.isAnalyzing
                    theme: root.theme
                    elevated: false
                    Layout.fillWidth: true
                    implicitHeight: 74

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 16
                        spacing: 10

                        Text {
                            text: root.tr("status_analyzing")
                            color: theme.textPrimary
                            font.family: theme.fontFamily
                            font.pixelSize: 13
                            font.weight: Font.DemiBold
                        }

                        VanoProgressBar {
                            theme: root.theme
                            Layout.fillWidth: true
                            indeterminate: true
                        }
                    }
                }

                // 3. Analyzed Media Preview + Options
                ColumnLayout {
                    visible: bridge.hasMedia
                    Layout.fillWidth: true
                    spacing: 14
                    opacity: bridge.hasMedia ? 1.0 : 0.0
                    Behavior on opacity { NumberAnimation { duration: 200 } }

                    MediaPreviewCard {
                        theme: root.theme
                        Layout.fillWidth: true
                        title: bridge.mediaTitle
                        platform: bridge.mediaPlatform
                        duration: bridge.mediaDuration
                        maxRes: bridge.mediaMaxRes
                        thumbnailUrl: bridge.mediaThumbnail
                        brandSymbolUrl: bridge.brandSymbolUrl
                        maxResLabel: root.tr("max_res")
                    }

                    // Mode Switcher (Video / Audio Only)
                    Rectangle {
                        Layout.alignment: Qt.AlignLeft
                        radius: 10
                        color: theme.bgSubCard
                        border.width: 1
                        border.color: theme.borderSubtle
                        implicitWidth: modeRow.implicitWidth + 8
                        implicitHeight: 38

                        Row {
                            id: modeRow
                            anchors.centerIn: parent
                            spacing: 4

                            Repeater {
                                model: [
                                    { id: "video", icon: "video", key: "mode_video" },
                                    { id: "audio", icon: "audio", key: "mode_audio" }
                                ]

                                delegate: Rectangle {
                                    required property var modelData
                                    property bool active: bridge.mode === modelData.id
                                    implicitWidth: mInner.implicitWidth + 22
                                    implicitHeight: 30
                                    radius: 7
                                    color: active ? theme.electricPurple : (mMa.containsMouse ? theme.bgHover : "transparent")
                                    Behavior on color { ColorAnimation { duration: 140 } }

                                    Row {
                                        id: mInner
                                        anchors.centerIn: parent
                                        spacing: 6

                                        VanoIcon {
                                            iconName: modelData.icon
                                            iconColor: active ? "#FFFFFF" : theme.textSecondary
                                            iconSize: 14
                                            anchors.verticalCenter: parent.verticalCenter
                                        }

                                        Text {
                                            text: root.tr(modelData.key)
                                            color: active ? "#FFFFFF" : theme.textSecondary
                                            font.family: theme.fontFamily
                                            font.pixelSize: 12
                                            font.weight: active ? Font.DemiBold : Font.Medium
                                            anchors.verticalCenter: parent.verticalCenter
                                        }
                                    }

                                    MouseArea {
                                        id: mMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        enabled: !root.isBusy
                                        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        onClicked: bridge.setMode(modelData.id)
                                    }
                                }
                            }
                        }
                    }

                    // Responsive 3-column (or 1-column on narrow windows) controls grid
                    GridLayout {
                        Layout.fillWidth: true
                        columns: root.compactGrid ? 1 : 3
                        columnSpacing: 10
                        rowSpacing: 10

                        // Format Selector
                        VanoCard {
                            theme: root.theme
                            elevated: false
                            Layout.fillWidth: true
                            implicitHeight: 74

                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 5

                                Text {
                                    text: root.tr("format_label")
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                }

                                VanoComboBox {
                                    id: fmtCombo
                                    theme: root.theme
                                    Layout.fillWidth: true
                                    enabled: !root.isBusy
                                    model: bridge.formatOptions
                                    textRole: "label"
                                    currentIndex: {
                                        var opts = bridge.formatOptions
                                        for (var i = 0; i < opts.length; i++) {
                                            if (opts[i].id === bridge.selectedFormat) return i
                                        }
                                        return 0
                                    }
                                    onActivated: function(idx) {
                                        if (idx >= 0 && idx < bridge.formatOptions.length) {
                                            bridge.setSelectedFormat(bridge.formatOptions[idx].id)
                                        }
                                    }
                                }
                            }
                        }

                        // Quality / Bitrate Selector
                        VanoCard {
                            theme: root.theme
                            elevated: false
                            Layout.fillWidth: true
                            implicitHeight: 74

                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 5

                                Text {
                                    text: bridge.mode === "video" ? root.tr("quality_video_label") : root.tr("quality_audio_label")
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                }

                                VanoComboBox {
                                    id: qualCombo
                                    theme: root.theme
                                    Layout.fillWidth: true
                                    enabled: !root.isBusy
                                    model: bridge.qualityOptions
                                    textRole: "label"
                                    currentIndex: {
                                        var opts = bridge.qualityOptions
                                        for (var i = 0; i < opts.length; i++) {
                                            if (opts[i].id === bridge.selectedQuality) return i
                                        }
                                        return 0
                                    }
                                    onActivated: function(idx) {
                                        if (idx >= 0 && idx < bridge.qualityOptions.length) {
                                            bridge.setSelectedQuality(bridge.qualityOptions[idx].id)
                                        }
                                    }
                                }
                            }
                        }

                        // Destination Folder Picker
                        VanoCard {
                            theme: root.theme
                            elevated: false
                            Layout.fillWidth: true
                            implicitHeight: 74

                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 5

                                Text {
                                    text: root.tr("dest_label")
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                }

                                Rectangle {
                                    Layout.fillWidth: true
                                    implicitHeight: 34
                                    radius: theme.radiusSm
                                    color: folderMa.containsMouse ? theme.bgHover : theme.bgCard
                                    border.width: 1
                                    border.color: folderMa.containsMouse ? theme.accentBorder : theme.borderStrong

                                    RowLayout {
                                        anchors.fill: parent
                                        anchors.leftMargin: 10
                                        anchors.rightMargin: 10
                                        spacing: 8

                                        Text {
                                            Layout.fillWidth: true
                                            text: bridge.destFolder
                                            color: theme.textPrimary
                                            font.family: theme.fontFamily
                                            font.pixelSize: 12
                                            elide: Text.ElideMiddle
                                        }

                                        VanoIcon {
                                            iconName: "folder"
                                            iconColor: theme.accentText
                                            iconSize: 15
                                        }
                                    }

                                    MouseArea {
                                        id: folderMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        enabled: !root.isBusy
                                        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        onClicked: bridge.chooseFolder()
                                    }
                                }
                            }
                        }
                    }

                    // 3b. Optional Upscaling Section (only when higher target resolutions exist)
                    VanoCard {
                        visible: bridge.upscaleAvailable
                        theme: root.theme
                        elevated: false
                        Layout.fillWidth: true
                        implicitHeight: upCol.implicitHeight + 22

                        ColumnLayout {
                            id: upCol
                            anchors.fill: parent
                            anchors.margins: 11
                            spacing: 10

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 10

                                VanoSwitch {
                                    theme: root.theme
                                    checked: bridge.upscaleEnabled
                                    enabledState: !root.isBusy
                                    onToggled: function(st) { bridge.setUpscaleEnabled(st) }
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: root.tr("upscale_label")
                                    color: theme.textPrimary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 12
                                    font.weight: Font.Medium
                                    elide: Text.ElideRight
                                }

                                VanoComboBox {
                                    theme: root.theme
                                    Layout.preferredWidth: 160
                                    enabled: bridge.upscaleEnabled && !root.isBusy
                                    model: bridge.upscaleOptions
                                    textRole: "label"
                                    currentIndex: {
                                        var opts = bridge.upscaleOptions
                                        for (var i = 0; i < opts.length; i++) {
                                            if (opts[i].id === bridge.upscaleTarget) return i
                                        }
                                        return 0
                                    }
                                    onActivated: function(idx) {
                                        if (idx >= 0 && idx < bridge.upscaleOptions.length) {
                                            bridge.setUpscaleTarget(bridge.upscaleOptions[idx].id)
                                        }
                                    }
                                }
                            }

                            Rectangle {
                                visible: bridge.upscaleEnabled
                                Layout.fillWidth: true
                                implicitHeight: warnCol.implicitHeight + 16
                                radius: theme.radiusSm
                                color: theme.isDark ? "#1FF59E0B" : "#FFFBEB"
                                border.width: 1
                                border.color: theme.warning

                                ColumnLayout {
                                    id: warnCol
                                    anchors.fill: parent
                                    anchors.margins: 8
                                    spacing: 2

                                    Text {
                                        text: root.tr("upscale_warn_title")
                                        color: theme.warning
                                        font.family: theme.fontFamily
                                        font.pixelSize: 11
                                        font.weight: Font.Bold
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        text: root.tr("upscale_warn_body")
                                        color: theme.textSecondary
                                        font.family: theme.fontFamily
                                        font.pixelSize: 11
                                        wrapMode: Text.Wrap
                                    }
                                }
                            }
                        }
                    }

                    // 4. Primary Action OR Progress Panel
                    VanoButton {
                        visible: !root.isBusy
                        theme: root.theme
                        Layout.fillWidth: true
                        minHeight: 44
                        variant: "primary"
                        text: {
                            if (bridge.downloadState === "completed") return root.tr("new_download")
                            return root.tr("download_btn") + "  ·  " + bridge.selectedFormat.toUpperCase()
                        }
                        onClicked: bridge.startDownload()
                    }

                    // Active / Completed / Cancelled Progress Panel
                    VanoCard {
                        visible: root.isBusy || bridge.downloadState === "completed" || bridge.downloadState === "cancelled"
                        theme: root.theme
                        elevated: false
                        Layout.fillWidth: true
                        implicitHeight: progCol.implicitHeight + 24

                        ColumnLayout {
                            id: progCol
                            anchors.fill: parent
                            anchors.margins: 12
                            spacing: 10

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 8

                                Rectangle {
                                    width: 8
                                    height: 8
                                    radius: 4
                                    color: {
                                        if (bridge.downloadState === "completed") return theme.success
                                        if (bridge.downloadState === "cancelled") return theme.warning
                                        return theme.accentText
                                    }
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: bridge.statusText
                                    color: theme.textPrimary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 13
                                    font.weight: Font.DemiBold
                                    elide: Text.ElideRight
                                }

                                Text {
                                    visible: bridge.downloadedText.length > 0
                                    text: bridge.downloadedText
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 12
                                }

                                Text {
                                    visible: bridge.speedText.length > 0
                                    text: "•  " + bridge.speedText
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 12
                                }

                                Text {
                                    visible: bridge.etaText.length > 0
                                    text: "•  " + bridge.etaText
                                    color: theme.textSecondary
                                    font.family: theme.fontFamily
                                    font.pixelSize: 12
                                }

                                Text {
                                    text: Math.round(bridge.progressPercent) + "%"
                                    color: bridge.downloadState === "completed" ? theme.success : theme.accentText
                                    font.family: theme.fontFamily
                                    font.pixelSize: 12
                                    font.weight: Font.Bold
                                }
                            }

                            VanoProgressBar {
                                theme: root.theme
                                Layout.fillWidth: true
                                value: bridge.progressPercent
                                indeterminate: bridge.downloadState === "preparing"
                            }

                            RowLayout {
                                Layout.fillWidth: true

                                Text {
                                    Layout.fillWidth: true
                                    text: root.tr("open_folder_hint") + " " + bridge.destFolder
                                    color: theme.textMuted
                                    font.family: theme.fontFamily
                                    font.pixelSize: 11
                                    elide: Text.ElideMiddle
                                }

                                VanoButton {
                                    visible: root.isBusy
                                    theme: root.theme
                                    variant: "danger"
                                    minHeight: 30
                                    text: root.tr("cancel_btn")
                                    onClicked: bridge.cancelDownload()
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
