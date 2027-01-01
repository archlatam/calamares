/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Resumen", "Summary")
    subtitulo: config.message

    onActivada: { lista.model = null; lista.model = config.summaryModel }

    ListView {
        id: lista
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        spacing: 10
        model: config.summaryModel
        ScrollBar.vertical: ScrollBar { }
        delegate: Rectangle {
            required property var model
            width: ListView.view.width - 12
            height: caja.implicitHeight + 24
            radius: 10
            color: "#222428"
            Column {
                id: caja
                x: 14; y: 12
                width: parent.width - 28
                spacing: 6
                Label { text: model.title; font.bold: true; color: "#8fb4ff" }
                Label { text: model.message; width: parent.width; wrapMode: Text.WordWrap; textFormat: Text.RichText }
            }
        }
    }
}
