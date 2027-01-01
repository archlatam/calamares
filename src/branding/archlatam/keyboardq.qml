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

    RowLayout {
        Layout.fillWidth: true
        spacing: 12
        Label { text: p.t("Modelo", "Model") }
        ComboBox {
            Layout.fillWidth: true
            model: config.keyboardModelsModel
            textRole: "label"
            currentIndex: config.keyboardModelsModel.currentIndex
            onActivated: (i) => config.keyboardModelsModel.currentIndex = i
        }
    }

    RowLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 12
        Lista {
            rol: "label"
            model: config.keyboardLayoutsModel
            actual: config.keyboardLayoutsModel.currentIndex
            onElegido: (i) => config.keyboardLayoutsModel.currentIndex = i
        }
        Lista {
            rol: "label"
            model: config.keyboardVariantsModel
            actual: config.keyboardVariantsModel.currentIndex
            onElegido: (i) => config.keyboardVariantsModel.currentIndex = i
        }
    }

    TextField {
        Layout.fillWidth: true
        placeholderText: p.t("Escribe aquí para probar el teclado", "Type here to test your keyboard")
    }
}
