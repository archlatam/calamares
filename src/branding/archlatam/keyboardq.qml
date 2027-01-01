/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Teclado", "Keyboard")
    subtitulo: p.t("Elige la distribución y pruébala abajo.", "Choose a layout and try it below.")

    component Selector: ComboBox {
        id: selector
        property var lista
        Layout.fillWidth: true
        model: lista
        textRole: "label"

        // La lista de variantes se rehace al cambiar de distribución
        function marcar() { currentIndex = Qt.binding(() => lista.currentIndex) }
        Component.onCompleted: marcar()
        onCountChanged: Qt.callLater(marcar)
        onActivated: (indice) => lista.currentIndex = indice
    }

    GridLayout {
        columns: 2
        columnSpacing: 12
        rowSpacing: 12
        Layout.fillWidth: true

        Label { text: p.t("Modelo", "Model") }
        Selector { lista: config.keyboardModelsModel }
        Label { text: p.t("Distribución", "Layout") }
        Selector { lista: config.keyboardLayoutsModel }
        Label { text: p.t("Variante", "Variant") }
        Selector { lista: config.keyboardVariantsModel }
    }

    TextField {
        Layout.fillWidth: true
        placeholderText: p.t("Escribe aquí para probar el teclado", "Type here to test your keyboard")
    }

    Item { Layout.fillHeight: true }
}
