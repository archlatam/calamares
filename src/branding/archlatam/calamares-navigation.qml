/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Layouts
import io.calamares.ui 1.0

Rectangle {
    id: bar
    color: "#1a1c20"
    implicitHeight: 68
    height: 68

    component Btn: Rectangle {
        id: btn
        property string label
        property bool primary: false
        signal clicked()
        implicitWidth: Math.max(110, t.implicitWidth + 40)
        implicitHeight: 40
        radius: 10
        opacity: enabled ? 1 : 0.4
        color: primary ? (area.containsMouse ? "#b9cfff" : "#8fb4ff")
                       : (area.containsMouse ? "#34363c" : "#24262a")
        activeFocusOnTab: true
        border.width: activeFocus ? 2 : 0
        border.color: "#eef1f8"
        Keys.onReturnPressed: clicked()
        Keys.onSpacePressed: clicked()
        Text {
            id: t
            anchors.centerIn: parent
            // Calamares marks keyboard shortcuts with "&"
            text: btn.label.replace("&", "")
            color: btn.primary ? "#0f1530" : "#eef1f8"
            font.pixelSize: 14
            font.bold: btn.primary
        }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: btn.clicked() }
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 18
        spacing: 10

        Btn {
            label: ViewManager.quitLabel
            visible: ViewManager.quitVisible
            enabled: ViewManager.quitEnabled
            onClicked: ViewManager.quit()
        }
        Item { Layout.fillWidth: true }
        Btn {
            label: ViewManager.backLabel
            visible: ViewManager.backAndNextVisible
            enabled: ViewManager.backEnabled
            onClicked: ViewManager.back()
        }
        Btn {
            primary: true
            label: ViewManager.nextLabel
            visible: ViewManager.backAndNextVisible
            enabled: ViewManager.nextEnabled
            onClicked: ViewManager.next()
        }
    }
}
