/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: config.failed ? p.t("La instalación falló", "Installation failed")
                          : p.t("Instalación completa", "Installation complete")
    subtitulo: config.failed ? config.failureMessage
                             : p.t("ArchLatam ya está instalado en tu equipo.", "ArchLatam is now installed on your computer.")

    ScrollView {
        visible: config.failed
        Layout.fillWidth: true
        Layout.fillHeight: true
        TextArea { readOnly: true; text: config.failureDetails; textFormat: TextEdit.PlainText; wrapMode: TextEdit.Wrap }
    }
    CheckBox {
        // 0 = nunca reiniciar, 3 = siempre
        visible: !config.failed && config.restartNowMode !== 0
        enabled: config.restartNowMode !== 3
        checked: config.restartNowWanted
        text: p.t("Reiniciar al cerrar el instalador", "Restart when closing the installer")
        onToggled: config.restartNowWanted = checked
    }
    Item { Layout.fillHeight: true; visible: !config.failed }
}
