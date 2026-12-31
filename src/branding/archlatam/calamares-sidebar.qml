/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Layouts
import io.calamares.ui 1.0

Rectangle {
    color: "#14161a"
    implicitWidth: 230
    width: 230

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 4

        RowLayout {
            spacing: 10
            Layout.bottomMargin: 20
            Image {
                source: "logo.png"
                sourceSize: Qt.size(64, 64)
                Layout.preferredWidth: 32
                Layout.preferredHeight: 32
            }
            Text { text: "ArchLatam"; color: "#eef1f8"; font.pixelSize: 18; font.bold: true }
        }

        Repeater {
            model: ViewManager
            Rectangle {
                id: step
                required property int index
                required property string display
                readonly property bool current: index === ViewManager.currentStepIndex
                readonly property bool done: index < ViewManager.currentStepIndex
                Layout.fillWidth: true
                Layout.preferredHeight: 38
                radius: 10
                color: current ? "#2d2f33" : "transparent"

                Rectangle {
                    x: 12
                    anchors.verticalCenter: parent.verticalCenter
                    width: 8; height: 8; radius: 4
                    color: step.current || step.done ? "#8fb4ff" : "#4a4d55"
                }
                Text {
                    x: 30
                    width: parent.width - 36
                    anchors.verticalCenter: parent.verticalCenter
                    text: step.display
                    elide: Text.ElideRight
                    color: "#eef1f8"
                    opacity: step.current ? 1 : step.done ? 0.75 : 0.5
                    font.pixelSize: 13
                }
            }
        }
        Item { Layout.fillHeight: true }
    }
}
