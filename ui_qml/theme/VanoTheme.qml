import QtQuick

QtObject {
    id: theme

    property bool isDark: true

    // Official VANO Palette (Balanced Ribbon)
    readonly property color deepPurple: "#5B21B6"
    readonly property color electricPurple: "#7C3AED"
    readonly property color softLavender: "#A78BFA"

    // Layered Neutral Surfaces (crafted individually for Light & Dark)
    readonly property color bgCanvas: isDark ? "#09090B" : "#F5F6FA"
    readonly property color bgSidebar: isDark ? "#0D0E12" : "#FFFFFF"
    readonly property color bgCard: isDark ? "#111218" : "#FFFFFF"
    readonly property color bgSubCard: isDark ? "#161822" : "#F8F9FC"
    readonly property color bgInput: isDark ? "#151720" : "#F8F9FC"
    readonly property color bgInputFocus: isDark ? "#111218" : "#FFFFFF"
    readonly property color bgHover: isDark ? "#1E212E" : "#EEF0F6"

    // Borders & Subtle Inner Highlights
    readonly property color borderSubtle: isDark ? "#1F2230" : "#E5E7EB"
    readonly property color borderStrong: isDark ? "#2D3145" : "#D1D5DB"
    readonly property color innerHighlight: isDark ? "#1FFFFFFF" : "#CCFFFFFF"

    // Typography
    readonly property string fontFamily: "Segoe UI Variable, Segoe UI, Inter, sans-serif"
    readonly property color textPrimary: isDark ? "#F8FAFC" : "#0F172A"
    readonly property color textSecondary: isDark ? "#A1A1AA" : "#475569"
    readonly property color textMuted: isDark ? "#71717A" : "#94A3B8"

    // Accents & Semantic States
    readonly property color accentPrimary: electricPurple
    readonly property color accentText: isDark ? softLavender : electricPurple
    readonly property color accentTint: isDark ? "#247C3AED" : "#147C3AED"
    readonly property color accentBorder: isDark ? "#4D7C3AED" : "#337C3AED"

    readonly property color success: isDark ? "#34D399" : "#10B981"
    readonly property color successTint: isDark ? "#1F10B981" : "#1410B981"
    readonly property color danger: isDark ? "#F87171" : "#DC2626"
    readonly property color dangerTint: isDark ? "#24EF4444" : "#14DC2626"
    readonly property color warning: isDark ? "#FBBF24" : "#D97706"

    // Radii & Spacing
    readonly property int radiusSm: 8
    readonly property int radiusMd: 12
    readonly property int radiusLg: 16
    readonly property int spacingSm: 8
    readonly property int spacingMd: 14
    readonly property int spacingLg: 20
}
