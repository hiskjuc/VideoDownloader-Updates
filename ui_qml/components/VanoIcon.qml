import QtQuick

Image {
    id: root
    property string iconName: "home"
    property color iconColor: "#94A3B8"
    property int iconSize: 18

    width: iconSize
    height: iconSize
    sourceSize.width: iconSize * 2
    sourceSize.height: iconSize * 2
    smooth: true
    mipmap: true

    function svgDataUri(name, col) {
        var c = col.toString()
        var paths = {
            "home": '<path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "settings": '<circle cx="12" cy="12" r="3" stroke="' + c + '" stroke-width="2"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09c-.66 0-1.25.4-1.51 1z" stroke="' + c + '" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
            "info": '<circle cx="12" cy="12" r="9" stroke="' + c + '" stroke-width="2"/><path d="M12 16v-4M12 8h.01" stroke="' + c + '" stroke-width="2.2" stroke-linecap="round"/>',
            "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "folder": '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "sun": '<circle cx="12" cy="12" r="4" stroke="' + c + '" stroke-width="2"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" stroke="' + c + '" stroke-width="2" stroke-linecap="round"/>',
            "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "close": '<path d="M18 6L6 18M6 6l12 12" stroke="' + c + '" stroke-width="2.2" stroke-linecap="round"/>',
            "download": '<path d="M12 3v12m0 0l-4-4m4 4l4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "video": '<rect x="2" y="6" width="14" height="12" rx="2" stroke="' + c + '" stroke-width="2"/><path d="M16 10l6-3v10l-6-3z" stroke="' + c + '" stroke-width="2" stroke-linejoin="round"/>',
            "audio": '<path d="M9 18V5l12-2v13" stroke="' + c + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" stroke="' + c + '" stroke-width="2"/><circle cx="18" cy="16" r="3" stroke="' + c + '" stroke-width="2"/>'
        }
        var body = paths[name] || paths["home"]
        var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">' + body + '</svg>'
        return "data:image/svg+xml;utf8," + encodeURIComponent(svg)
    }

    source: svgDataUri(iconName, iconColor)
}
