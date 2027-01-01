# Plan de interfaz

Objetivo: modificar la interfaz del instalador todo lo que se pueda.
Base: Calamares 3.4.3, rama `archlatam`.

## Reglas

- Un cambio por commit, probado antes de seguir.
- Todo lo que toque discos se prueba solo en una VM.
- Los cambios de `settings.conf` se repiten en `settings_online_nvidia.conf`.

## Antes de empezar

- [ ] Confirmar que el PKGBUILD compila los módulos `welcomeq`, `localeq`,
      `keyboardq`, `usersq`, `summaryq`, `finishedq` y `packagechooserq`
      (ninguno en `SKIP_MODULES`).
- [x] Crear el branding `src/branding/archlatam` (base: repo `archlatam/branding`),
      añadirlo a `src/branding/CMakeLists.txt` y usar `branding: archlatam`.

## Ajustes tras la primera prueba

- [x] Bienvenida: botón de notas de la versión en lugar del de soporte.
- [x] Usuarios: sin opción de inicio de sesión automático.
- [x] Presentación: un icono distinto en cada diapositiva.
- [x] Teclado: aplicar la distribución en la sesión del usuario live (probar).
- [x] Idioma: barra lateral y diapositivas siguen el idioma elegido (probar).
- [x] Enlaces de bienvenida: abrirlos como el usuario live (probar).

## Fase 1: correcciones

- [ ] Etiquetas de particiones con los colores de la paleta, para que se lean
      en tema oscuro (`src/modules/partition/gui/PartitionLabelsView.cpp`).
- [ ] BIOS: evitar el cierre al reconstruir la lista de gestores de arranque
      (`src/modules/partition/core/BootLoaderModel.cpp`): quitar filas en vez
      de llamar a `clear()` dentro de un reinicio del modelo.
- [ ] BIOS: dejar 1 MiB antes de cada partición lógica y contarlas para el
      límite de MBR (`PartitionLayout.cpp` y `PartitionLayout.h`).
- [ ] Revisar `PartitionActions.cpp`: en BIOS se crea la partición `bios_grub`
      sin comprobar si la tabla es GPT o MBR.
- [ ] Probar en VM en modo BIOS con disco MBR y GPT, con GRUB y con Limine.

## Fase 2: páginas en QML

Se cambia una página por vez. El diseño de cada una va en
`src/branding/archlatam/<módulo>.qml`.

- [x] `welcome@online` → `welcomeq@online`
- [ ] `locale` → `localeq`
- [ ] `keyboard` → `keyboardq`
- [ ] `summary` → `summaryq`
- [ ] `finished` → `finishedq`
- [ ] `users` → `usersq` (comprobar que no falte ninguna opción actual)
- [ ] `packagechooser@desktop` → `packagechooserq@desktop`
- [ ] `packagechooser@bootloader` → `packagechooserq@bootloader`, al final:
      `partition`, `pacstrap`, `postcfg` y `bootloader` dependen de la elección.
- [ ] `packagechooser@nvidia` (solo en `settings_online_nvidia.conf`).

## Fase 3: ventana

- [ ] Ventana a pantalla completa con fondo (`productWallpaper`) y panel
      central translúcido. Requiere cambios en C++
      (`CalamaresWindow.cpp`, `ViewManager.cpp` y la carga de QML).
- [ ] Barra lateral, botones y presentación propios.

## Fase 4: discos y paquetes

`partition` y `netinstall` no tienen versión QML.

- [ ] Estilizarlos con `stylesheet.qss`.
- [ ] Rediseñar la página de elección de disco (C++).
- [ ] Rediseñar el editor de particiones (C++).
