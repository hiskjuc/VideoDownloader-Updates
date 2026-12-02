import QtQuick

Rectangle {
    id: root
    required property var theme
    property string text: ""
    property string tone: "accent" // accent | neutral | success | warning | danger

    radius: 6
    implicitWidth: badgeText.implicitWidth + 14
    implicitHeight: 22
    border.width: 1

    color: {
        if (tone === "success") return theme.successTint
        if (tone === "danger") return theme.dangerTint
        if (tone === "neutral") return theme.bgCard
        return theme.accentTint
    }

    border.color: {
        if (tone === "success") return theme.success
        if (tone === "danger") return theme.danger
        if (tone === "neutral") return theme.borderSubtle
        return theme.accentBorder
    }

    Text {
        id: badgeText
        anchors.centerIn: parent
        text: root.text
        font.family: theme.fontFamily
        font.pixelSize: 10
        font.weight: Font.Bold
        color: {
            if (tone === "success") return theme.success
            if (tone === "danger") return theme.danger
            if (tone === "neutral") return theme.textSecondary
            return theme.accentText
        }
    }
}
