/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Bienvenido a ArchLatam", "Welcome to ArchLatam")
    subtitulo: config.requirementsModel.satisfiedRequirements
        ? p.t("Elige tu idioma para comenzar.", "Choose your language to begin.")
        : config.warningMessage

    Connections {
        target: config
        function onLocaleIndexChanged() { p.refrescar() }
    }

    Image {
        source: "welcome.png"
        fillMode: Image.PreserveAspectFit
        Layout.fillWidth: true
        Layout.preferredHeight: 150
    }

    // Requisitos que no se cumplen
    Repeater {
        model: config.unsatisfiedRequirements
        Label {
            required property var model
            text: "• " + model.negatedText
            color: model.mandatory ? "#ff8f8f" : "#f5c27a"
            wrapMode: Text.WordWrap
            textFormat: Text.StyledText
            Layout.fillWidth: true
        }
    }

    RowLayout {
        spacing: 12
        Layout.alignment: Qt.AlignHCenter
        Label { text: p.t("Idioma", "Language") }
        ComboBox {
            Layout.preferredWidth: 320
            model: config.languagesModel
            textRole: "label"
            currentIndex: config.localeIndex
            onActivated: (indice) => config.localeIndex = indice
        }
    }

    Item { Layout.fillHeight: true }

    RowLayout {
        spacing: 10
        Button {
            visible: config.knownIssuesUrl !== ""
            text: p.t("Reportar un problema", "Report an issue")
            onClicked: config.openUrl(config.knownIssuesUrl)
        }
        Button {
            visible: config.releaseNotesUrl !== ""
            text: p.t("Notas de la versión", "Release notes")
            onClicked: config.openUrl(config.releaseNotesUrl)
        }
    }
}
