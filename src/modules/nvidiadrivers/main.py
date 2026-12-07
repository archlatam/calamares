#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# === This file is part of Calamares - <https://calamares.io> ===
#
#   SPDX-FileCopyrightText: 2026 CoreLinux
#   SPDX-License-Identifier: GPL-3.0-or-later
#
#   Calamares is Free Software: see the License-Identifier above.
#

import os
import re
import glob
import subprocess

import libcalamares
from libcalamares.utils import target_env_process_output


def pretty_name():
    return "Instalar drivers NVIDIA"


def _code_from_name(name):
    """Two-letter GPU architecture code from an lspci/udev description."""
    m = re.search(r"NVIDIA Corporation\s+([A-Za-z0-9]+)", name or "", re.I)
    if not m:
        return None
    code = m.group(1)[:2].upper()
    return code if re.fullmatch(r"[A-Z0-9]{2}", code) else None


def _detect_nvidia():
    """
    Detecta una GPU NVIDIA en el sistema live.

    Devuelve (descripcion, codigo_de_arquitectura). El codigo se lee de lspci
    o del PCI_ID de sysfs y manda antes que el regex sobre la descripcion.
    """
    try:
        out = subprocess.check_output(
            ["lspci"], text=True, stderr=subprocess.DEVNULL
        )
        for line in out.splitlines():
            if (
                re.search(r"(VGA|3D|Display).*controller", line, re.I)
                and "nvidia" in line.lower()
            ):
                return line, _code_from_name(line)
    except Exception:
        pass

    # Respaldo por sysfs: vendor 0x10de (NVIDIA), clase 0x03 (display)
    for dev in glob.glob("/sys/bus/pci/devices/*"):
        try:
            with open(os.path.join(dev, "vendor")) as f:
                if f.read().strip() != "0x10de":
                    continue
            with open(os.path.join(dev, "class")) as f:
                if not f.read().strip().startswith("0x03"):
                    continue
        except OSError:
            continue

        # Intentar obtener el nombre comercial desde udev/hwdb.
        model = None
        try:
            out = subprocess.check_output(
                ["udevadm", "info", "-q", "property", "-p", dev],
                text=True,
                stderr=subprocess.DEVNULL,
            )
            for line in out.splitlines():
                if line.startswith("ID_MODEL_FROM_DATABASE="):
                    model = line.split("=", 1)[1]
                elif line.startswith("ID_MODEL=") and not model:
                    model = line.split("=", 1)[1]
        except Exception:
            pass

        # Un nombre de udev generico no basta: probar lspci con el slot o
        # con el PCI_ID que trae el uevent, como hace Aequalyn.
        code = _code_from_name(model)
        if not code:
            try:
                slot = devid = ""
                with open(os.path.join(dev, "uevent")) as f:
                    for line in f:
                        if line.startswith("PCI_SLOT_NAME="):
                            slot = line.split("=", 1)[1].strip()
                        elif line.startswith("PCI_ID=10DE:"):
                            devid = line.split(":", 1)[1].strip()
                name = ""
                if slot:
                    name = subprocess.check_output(
                        ["lspci", "-s", slot], text=True,
                        stderr=subprocess.DEVNULL)
                if not name and devid:
                    name = subprocess.check_output(
                        ["lspci", "-nn", "-d", "10de:" + devid],
                        text=True, stderr=subprocess.DEVNULL)
                code = _code_from_name(name)
                if not model and name:
                    model = name.strip()
            except Exception:
                pass

        return model or "NVIDIA (sysfs)", code

    return None, None


def _driver_packages(gpu, code=None):
    """
    Devuelve la lista de paquetes según la generación de la GPU.

    El código de arquitectura (leído de sysfs/lspci) manda; el regex sobre
    la descripción queda como respaldo. GF/G8/G9/GT/G2 (390xx/340xx) no se
    añaden: esas GPU siguen sin driver compatible.
    """
    open_pkgs = [
        "nvidia-open-dkms",
        "nvidia-utils",
        "nvidia-settings",
        "lib32-nvidia-utils",
        "libva-nvidia-driver",
    ]
    legacy_580 = [
        "nvidia-580xx-dkms",
        "nvidia-580xx-utils",
        "nvidia-580xx-settings",
        "lib32-nvidia-580xx-utils",
    ]
    legacy_470 = [
        "nvidia-470xx-dkms",
        "nvidia-470xx-utils",
        "nvidia-470xx-settings",
        "lib32-nvidia-470xx-utils",
    ]

    if code:
        code = code.upper()
        if code in ("GB", "AD", "GA", "TU", "GH"):
            return open_pkgs
        if code in ("GV", "GP", "GM"):
            return legacy_580
        if code == "GK":
            return legacy_470
        return None

    # Turing o superior: driver open
    if re.search(r"GTX 16|RTX|TU1|GA1|AD1|GH1|GB[12]", gpu, re.I):
        return open_pkgs

    # Maxwell, Pascal, Volta: legacy 580xx
    if re.search(
        r"GTX (75|9|10)|GM[0-9]|GP[0-9]|GV1|TITAN (X|V)|MX1[0-9]{2}",
        gpu,
        re.I,
    ):
        return legacy_580

    # Kepler: legacy 470xx
    if re.search(
        r"\bGK[0-9]{2,3}|GTX (6[0-9]{2}|7[6-9][0-9])|GTX TITAN(?! X)"
        r"|(Quadro|Tesla|GRID) K[0-9]",
        gpu,
        re.I,
    ):
        return legacy_470

    return None


def _kernel_headers(root):
    """
    Detecta los kernels instalados en el target y devuelve sus paquetes
    de headers. Si no puede detectarlos, usa linux-headers por defecto.
    """
    headers = set()
    moddir = os.path.join(root, "usr/lib/modules")

    if os.path.isdir(moddir):
        for entry in os.listdir(moddir):
            pkgbase = os.path.join(moddir, entry, "pkgbase")
            if os.path.isfile(pkgbase):
                with open(pkgbase) as f:
                    pkgbase_name = f.read().strip()
                if pkgbase_name:
                    headers.add(pkgbase_name + "-headers")

    return sorted(headers) or ["linux-headers"]


def _run_target(command):
    """
    Ejecuta un comando dentro del sistema instalado
    y registra su salida en el log de Calamares.
    """
    def log_output(line):
        libcalamares.utils.debug(
            "nvidiadrivers: " + line.rstrip()
        )

    libcalamares.utils.debug(
        "nvidiadrivers: ejecutando " + " ".join(command)
    )
    target_env_process_output(command, log_output)


def _prefer_prebuilt_open(packages, root):
    """
    Use the prebuilt open modules instead of nvidia-open-dkms when every
    installed kernel has a prebuilt variant (linux -> nvidia-open,
    linux-lts -> nvidia-open-lts). Other kernels keep DKMS. This is the
    Aequalyn rule: no DKMS build during the install.
    """
    if "nvidia-open-dkms" not in packages:
        return packages
    if not libcalamares.job.configuration.get("preferPrebuiltOpen", True):
        return packages

    moddir = os.path.join(root, "usr", "lib", "modules")
    kernels = set()
    if os.path.isdir(moddir):
        for entry in os.listdir(moddir):
            pkgbase = os.path.join(moddir, entry, "pkgbase")
            if os.path.isfile(pkgbase):
                with open(pkgbase) as f:
                    name = f.read().strip()
                if name:
                    kernels.add(name)
    if not kernels or kernels - {"linux", "linux-lts"}:
        return packages

    wanted = []
    if "linux" in kernels:
        wanted.append("nvidia-open")
    if "linux-lts" in kernels:
        wanted.append("nvidia-open-lts")

    for pkg in wanted:
        try:
            target_env_process_output(["pacman", "-Si", pkg],
                                      lambda line: None)
        except Exception:
            return packages

    out = []
    for pkg in packages:
        if pkg == "nvidia-open-dkms":
            out.extend(wanted)
        else:
            out.append(pkg)
    libcalamares.utils.debug(
        "nvidiadrivers: usando modulos open precompilados: " + ", ".join(wanted)
    )
    return out


# def _installation_allowed():
#     """
#     Comprueba si el módulo está habilitado y si el usuario seleccionó
#     la opción en la interfaz.
#     """
#     conf = libcalamares.job.configuration
#
#     if not conf.get("enabled", True):
#         return False
#
#     chooser_id = conf.get("packagechooserId", "")
#     if chooser_id:
#         key = "packagechooser_" + chooser_id
#         choice = libcalamares.globalstorage.value(key)
#         # Si no existe la clave o está vacía, el usuario no lo seleccionó.
#         if not choice:
#             return False
#
#     return True

def _installation_allowed():
    """
    Comprueba si el módulo está habilitado y si el usuario
    seleccionó instalar los drivers NVIDIA.
    """
    conf = libcalamares.job.configuration

    if not conf.get("enabled", True):
        return False

    chooser_id = conf.get("packagechooserId", "nvidia")
    key = "packagechooser_" + chooser_id

    choice = libcalamares.globalstorage.value(key)

    libcalamares.utils.debug(
        "nvidiadrivers: valor de selección: " + repr(choice)
    )

    if not choice:
        libcalamares.utils.debug(
            "nvidiadrivers: usuario omitió la instalación NVIDIA"
        )
        return False

    return "nvidia" in str(choice).split(",")


def _write_configs(root):
    """
    Escribe la configuración de KMS y de mkinitcpio en el target.
    """
    modprobe_dir = os.path.join(root, "etc/modprobe.d")
    os.makedirs(modprobe_dir, exist_ok=True)
    with open(os.path.join(modprobe_dir, "nvidia.conf"), "w") as f:
        f.write("options nvidia_drm modeset=1\n")

    mkinitcpio_dir = os.path.join(root, "etc/mkinitcpio.conf.d")
    os.makedirs(mkinitcpio_dir, exist_ok=True)
    with open(os.path.join(mkinitcpio_dir, "nvidia.conf"), "w") as f:
        f.write(
            "MODULES+=(nvidia nvidia_modeset nvidia_uvm nvidia_drm)\n"
        )


def run():
    if not _installation_allowed():
        libcalamares.utils.debug(
            "nvidiadrivers: desactivado por configuración o elección del usuario"
        )
        return None

    gpu, gpu_code = _detect_nvidia()
    if not gpu:
        libcalamares.utils.debug(
            "nvidiadrivers: no se detectó GPU NVIDIA"
        )
        return None

    packages = _driver_packages(gpu, gpu_code)
    if not packages:
        message = (
            "GPU NVIDIA detectada pero sin driver compatible: "
            + gpu
            + ". Desmarcá 'Instalar drivers NVIDIA' o usá nouveau."
        )
        libcalamares.utils.warning("nvidiadrivers: " + message)
        return ("nvidiadrivers", message)

    root = libcalamares.globalstorage.value("rootMountPoint")
    if not root:
        return ("nvidiadrivers", "rootMountPoint no está definido")

    headers = _kernel_headers(root)
    packages = _prefer_prebuilt_open(packages, root)

    try:
        # Instalar cabeceras para DKMS
        _run_target(
            ["pacman", "-S", "--noconfirm", "--needed"] + headers
        )

        # Instalar drivers NVIDIA
        _run_target(
            ["pacman", "-S", "--noconfirm", "--needed"] + packages
        )

        # nvidia-prime es opcional: no debe abortar la instalación del driver.
        # Se instala después de nvidia-utils/nvidia-580xx-utils para que, en
        # la rama legacy, pacman resuelva nvidia-utils con el paquete 580xx.
        try:
            _run_target(
                ["pacman", "-S", "--noconfirm", "--needed", "nvidia-prime"]
            )
        except Exception as e:
            libcalamares.utils.warning(
                "nvidiadrivers: no se pudo instalar nvidia-prime: " + str(e)
            )

        # Configurar KMS y mkinitcpio
        _write_configs(root)

        # Regenerar initramfs
        if libcalamares.job.configuration.get(
            "regenerateInitramfs", True
        ):
            _run_target(["mkinitcpio", "-P"])

    except subprocess.CalledProcessError as e:
        return (
            "nvidiadrivers",
            "Fallo instalando NVIDIA: " + str(e),
        )
    except Exception as e:
        return (
            "nvidiadrivers",
            "Error configurando NVIDIA: " + str(e),
        )

    return None
