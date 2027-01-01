/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Elige una opción", "Choose an option")

    function ruta(s) { return s === "" ? "" : s.startsWith(":") ? "qrc" + s : "file://" + s }

    // Se vuelve a crear la lista para traducir nombres y descripciones
    onActivada: { lista.model = null; lista.model = config.itemsModel }
    Component.onCompleted: {
        refrescar()
        if (config.packageChoice === "")
            config.packageChoice = config.defaultId
    }

    GridView {
        id: lista
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        model: config.itemsModel
        readonly property int columnas: Math.max(1, Math.floor(width / 250))
        cellWidth: width / columnas
        cellHeight: 280
        ScrollBar.vertical: ScrollBar { }
        delegate: Item {
            required property var model
            width: lista.cellWidth
            height: lista.cellHeight
            Rectangle {
                readonly property bool elegido: config.packageChoice === model.itemId
                anchors.fill: parent
                anchors.margins: 6
                radius: 12
                color: elegido ? "#2d3650" : area.containsMouse ? "#2d2f33" : "#222428"
                border.width: elegido || activeFocus ? 2 : 0
                border.color: "#8fb4ff"
                activeFocusOnTab: true
                Keys.onSpacePressed: config.packageChoice = model.itemId
                Keys.onReturnPressed: config.packageChoice = model.itemId
                MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: config.packageChoice = model.itemId }
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    Image {
                        source: p.ruta(model.screenshot)
                        visible: status === Image.Ready
                        fillMode: Image.PreserveAspectFit
                        sourceSize.width: 480
                        Layout.fillWidth: true
                        Layout.preferredHeight: 120
                    }
                    Label { text: model.name; font.bold: true; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                    Label {
                        text: model.description
                        font.pixelSize: 12
                        opacity: 0.75
                        wrapMode: Text.WordWrap
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        ToolTip.visible: truncated && area.containsMouse
                        ToolTip.text: text
                    }
                }
            }
        }
    }
}
