import QtQuick
import QtQuick.Controls

ComboBox {
    id: control
    required property var theme

    implicitHeight: 36
    font.family: theme.fontFamily
    font.pixelSize: 12

    function resolveOptionText(idx, mData, mdl) {
        var role = control.textRole
        if (mData !== undefined && mData !== null) {
            if (!role || typeof mData === "string" || typeof mData === "number") {
                return String(mData)
            }
            if (typeof mData === "object" && mData[role] !== undefined && mData[role] !== null) {
                return String(mData[role])
            }
        }
        if (mdl !== undefined && mdl !== null) {
            if (role && mdl[role] !== undefined && mdl[role] !== null) {
                return String(mdl[role])
            }
            if (mdl.modelData !== undefined && mdl.modelData !== null) {
                if (role && typeof mdl.modelData === "object" && mdl.modelData[role] !== undefined) {
                    return String(mdl.modelData[role])
                }
                return String(mdl.modelData)
            }
        }
        var src = control.model
        if (src && idx >= 0 && src[idx] !== undefined && src[idx] !== null) {
            var entry = src[idx]
            if (role && typeof entry === "object" && entry[role] !== undefined) {
                return String(entry[role])
            }
            return String(entry)
        }
        return ""
    }

    delegate: ItemDelegate {
        id: itemDel
        width: ListView.view ? ListView.view.width : Math.max(0, control.width - 12)
        implicitHeight: 34
        leftPadding: 10
        rightPadding: 10
        hoverEnabled: true
        highlighted: control.highlightedIndex === index

        contentItem: Text {
            text: control.resolveOptionText(
                index,
                typeof modelData !== "undefined" ? modelData : undefined,
                typeof model !== "undefined" ? model : undefined
            )
            color: control.currentIndex === index ? control.theme.accentText : control.theme.textPrimary
            font.family: control.theme.fontFamily
            font.pixelSize: 12
            font.weight: control.currentIndex === index ? Font.DemiBold : Font.Normal
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
        }

        background: Rectangle {
            radius: 6
            color: (itemDel.highlighted || itemDel.hovered)
                ? control.theme.accentTint
                : (control.currentIndex === index ? control.theme.bgHover : "transparent")
        }
    }

    indicator: Canvas {
        id: arrowCanvas
        x: control.width - width - 10
        y: (control.availableHeight - height) / 2
        width: 10
        height: 6
        contextType: "2d"

        property color arrowColor: control.activeFocus ? theme.accentText : theme.textMuted
        onArrowColorChanged: requestPaint()

        onPaint: {
            if (!context) return
            context.reset()
            context.strokeStyle = arrowColor
            context.lineWidth = 1.6
            context.lineCap = "round"
            context.lineJoin = "round"
            context.beginPath()
            context.moveTo(1, 1)
            context.lineTo(5, 5)
            context.lineTo(9, 1)
            context.stroke()
        }
    }

    contentItem: Text {
        leftPadding: 10
        rightPadding: 26
        text: control.displayText
        font.family: theme.fontFamily
        font.pixelSize: 12
        font.weight: Font.Medium
        color: control.enabled ? theme.textPrimary : theme.textMuted
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    background: Rectangle {
        radius: theme.radiusSm
        color: !control.enabled ? theme.bgSubCard : (control.hovered ? theme.bgHover : theme.bgCard)
        border.width: control.activeFocus || control.popup.visible ? 1.5 : 1
        border.color: control.activeFocus || control.popup.visible ? theme.electricPurple : (control.hovered ? theme.accentBorder : theme.borderStrong)
        Behavior on border.color { ColorAnimation { duration: 120 } }
        Behavior on color { ColorAnimation { duration: 120 } }
    }

    readonly property Item popupListView: popupList

    popup: Popup {
        y: control.height + 4
        width: control.width
        implicitHeight: Math.min(contentItem.implicitHeight + 12, 240)
        padding: 6

        contentItem: ListView {
            id: popupList
            clip: true
            implicitHeight: contentHeight
            model: control.popup.visible ? control.delegateModel : null
            currentIndex: control.highlightedIndex
            spacing: 2
            ScrollIndicator.vertical: ScrollIndicator {}
        }

        background: Rectangle {
            radius: theme.radiusMd
            color: theme.bgCard
            border.width: 1
            border.color: theme.borderStrong
        }
    }
}
