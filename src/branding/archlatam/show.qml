/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import calamares.slideshow 1.0

Presentation {
    id: presentation

    function onActivate() { presentation.currentSlide = 0 }
    function onLeave() { }

    Timer {
        interval: 9000
        repeat: true
        running: presentation.activatedInCalamares
        onTriggered: presentation.goToNextSlide()
    }

    component Card: Slide {
        id: card
        property string heading
        property string body
        property string icono
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#1a1c20"
            Column {
                anchors.centerIn: parent
                width: parent.width - 100
                spacing: 18
                Image { source: card.icono; width: 96; height: 96; anchors.horizontalCenter: parent.horizontalCenter }
                Text { width: parent.width; text: card.heading; color: "#eef1f8"; font.pixelSize: 24; font.bold: true; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap }
                Text { width: parent.width; text: card.body; color: "#eef1f8"; opacity: 0.7; font.pixelSize: 14; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap }
            }
        }
    }

    Card { icono: "slide-instalar.png"; heading: "Instalando ArchLatam"; body: "Puede tardar varios minutos. No apagues el equipo." }
    Card { icono: "slide-actualizar.png"; heading: "Base Arch Linux"; body: "Actualiza el sistema con sudo pacman -Syu." }
    Card { icono: "slide-ayuda.png"; heading: "¿Necesitas ayuda?"; body: "github.com/archlatam/support" }
}
