/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

// Lista seleccionable con el estilo del instalador
Rectangle {
    id: raiz
    property alias model: lista.model
    property int actual: -1
    property string rol: "name"
    signal elegido(int indice, var datos)

    color: "#222428"
    radius: 10
    Layout.fillWidth: true
    Layout.fillHeight: true

    ListView {
        id: lista
        anchors.fill: parent
        anchors.margins: 6
        clip: true
        currentIndex: raiz.actual
        highlightMoveDuration: 0
        onCurrentIndexChanged: positionViewAtIndex(currentIndex, ListView.Contain)
        ScrollBar.vertical: ScrollBar { }
        delegate: ItemDelegate {
            required property int index
            required property var model
            width: ListView.view.width
            highlighted: index === raiz.actual
            text: model[raiz.rol]
            onClicked: raiz.elegido(index, model)
            background: Rectangle {
                radius: 8
                color: parent.highlighted ? "#8fb4ff" : parent.hovered ? "#2d2f33" : "transparent"
            }
        }
    }
}
