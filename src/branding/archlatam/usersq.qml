/* SPDX-License-Identifier: GPL-3.0-or-later */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Pagina {
    id: p
    titulo: p.t("Usuario", "User")

    component Campo: ColumnLayout {
        property alias etiqueta: nombre.text
        property alias valor: entrada.text
        property alias clave: entrada.echoMode
        property string aviso
        property bool grave: true
        signal editado(string texto)
        Layout.fillWidth: true
        spacing: 3
        Label { id: nombre }
        TextField {
            id: entrada
            Layout.fillWidth: true
            onTextEdited: parent.editado(text)
        }
        Label {
            text: parent.aviso
            visible: text !== ""
            color: parent.grave ? "#ff8f8f" : "#f5c27a"
            font.pixelSize: 12
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
    }

    ScrollView {
        id: zona
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth

        ColumnLayout {
            width: Math.min(zona.availableWidth, 520)
            spacing: 8

            Campo {
                etiqueta: p.t("Nombre completo", "Full name")
                valor: config.fullName
                onEditado: (v) => config.setFullName(v)
            }
            Campo {
                etiqueta: p.t("Nombre de usuario", "Login name")
                valor: config.loginName
                aviso: config.loginNameStatus
                onEditado: (v) => config.setLoginName(v)
            }
            Campo {
                etiqueta: p.t("Nombre del equipo", "Computer name")
                valor: config.hostname
                aviso: config.hostnameStatus
                onEditado: (v) => config.setHostName(v)
            }
            Campo {
                etiqueta: p.t("Contraseña", "Password")
                clave: TextInput.Password
                valor: config.userPassword
                onEditado: (v) => config.setUserPassword(v)
            }
            Campo {
                etiqueta: p.t("Repite la contraseña", "Repeat password")
                clave: TextInput.Password
                valor: config.userPasswordSecondary
                aviso: config.userPasswordMessage
                grave: config.userPasswordValidity === 2
                onEditado: (v) => config.setUserPasswordSecondary(v)
            }
            CheckBox {
                visible: config.permitWeakPasswords
                text: p.t("Exigir contraseñas seguras", "Require strong passwords")
                checked: config.requireStrongPasswords
                onToggled: config.setRequireStrongPasswords(checked)
            }
            CheckBox {
                id: misma
                visible: config.writeRootPassword
                text: p.t("Usar la misma contraseña para root", "Use the same password for root")
                checked: config.reuseUserPasswordForRoot
                onToggled: config.setReuseUserPasswordForRoot(checked)
            }
            Campo {
                visible: config.writeRootPassword && !config.reuseUserPasswordForRoot
                etiqueta: p.t("Contraseña de root", "Root password")
                clave: TextInput.Password
                valor: config.rootPassword
                onEditado: (v) => config.setRootPassword(v)
            }
            Campo {
                visible: config.writeRootPassword && !config.reuseUserPasswordForRoot
                etiqueta: p.t("Repite la contraseña de root", "Repeat root password")
                clave: TextInput.Password
                valor: config.rootPasswordSecondary
                aviso: config.rootPasswordMessage
                grave: config.rootPasswordValidity === 2
                onEditado: (v) => config.setRootPasswordSecondary(v)
            }
        }
    }
}
