/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Ubicación", "Location")
    subtitulo: p.t("Elige tu región y zona horaria.", "Choose your region and time zone.")

    readonly property var lugar: config.currentLocation

    function marcar() {
        if (!lugar)
            return
        config.regionalZonesModel.region = lugar.region
        regiones.actual = buscar(config.regionModel, lugar.region)
        zonas.actual = buscar(config.regionalZonesModel, lugar.zone)
    }
    function buscar(modelo, clave) {
        for (let i = 0; i < modelo.rowCount(); ++i)
            if (modelo.data(modelo.index(i, 0), Qt.UserRole) === clave)
                return i
        return -1
    }
    onLugarChanged: marcar()
    onActivada: marcar()

    RowLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 12
        Lista {
            id: regiones
            model: config.regionModel
            onElegido: (indice, datos) => {
                regiones.actual = indice
                zonas.actual = -1
                config.regionalZonesModel.region = datos.key
            }
        }
        Lista {
            id: zonas
            model: config.regionalZonesModel
            onElegido: (indice, datos) => config.setCurrentLocation(config.regionalZonesModel.region, datos.key)
        }
    }

    GridLayout {
        columns: 2
        columnSpacing: 12
        Layout.fillWidth: true

        Label { text: p.t("Idioma del sistema", "System language") }
        ComboBox {
            Layout.fillWidth: true
            model: config.supportedLocales
            displayText: config.currentLanguageStatus
            onActivated: (i) => config.setLanguageExplicitly(config.supportedLocales[i])
        }
        Label { text: p.t("Números y fechas", "Numbers and dates") }
        ComboBox {
            Layout.fillWidth: true
            model: config.supportedLocales
            displayText: config.currentLCStatus
            onActivated: (i) => config.currentLCCode = config.supportedLocales[i]
        }
    }
}
