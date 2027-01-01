/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

// Base común de las páginas: fondo, paleta, título e idioma
Rectangle {
    id: pagina
    property string titulo
    property string subtitulo
    property bool espanol: false
    default property alias contenido: cuerpo.data
    signal activada()

    // Textos propios en español o inglés según el idioma elegido
    function t(es, en) { return espanol ? es : en }
    function refrescar() { espanol = Qt.locale().name.startsWith("es") }
    function onActivate() { refrescar(); activada() }
    Component.onCompleted: refrescar()

    color: "#1a1c20"
    palette.window: "#1a1c20"
    palette.windowText: "#eef1f8"
    palette.base: "#24262a"
    palette.alternateBase: "#222428"
    palette.text: "#eef1f8"
    palette.button: "#2d2f33"
    palette.buttonText: "#eef1f8"
    palette.highlight: "#8fb4ff"
    palette.highlightedText: "#0f1530"
    palette.placeholderText: "#8b8f98"
    palette.mid: "#34363c"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 12
        Label { text: pagina.titulo; font.pixelSize: 24; font.bold: true; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Label { text: pagina.subtitulo; visible: text !== ""; opacity: 0.7; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        ColumnLayout { id: cuerpo; Layout.fillWidth: true; Layout.fillHeight: true; spacing: 10 }
    }
}
