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
from libcalamares.utils import check_target_env_call


def pretty_name():
    return "Instalar drivers NVIDIA"


def _detect_nvidia():
    """
    Detecta una GPU NVIDIA en el sistema live.

    Primero intenta con lspci; si no está disponible, usa sysfs y,
    cuando es posible, el nombre del dispositivo que proporciona udev.
    Devuelve la línea descriptiva de la GPU o None.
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
                return line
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
        try:
            out = subprocess.check_output(
                ["udevadm", "info", "-q", "property", "-p", dev],
                text=True,
                stderr=subprocess.DEVNULL,
            )
            for line in out.splitlines():
                if line.startswith("ID_MODEL_FROM_DATABASE="):
                    return line.split("=", 1)[1]
        except Exception:
            pass

        return "NVIDIA (sysfs)"

    return None


def _driver_packages(gpu):
    """
    Devuelve la lista de paquetes según la generación de la GPU.
    """
    # Turing o superior: driver open
    if re.search(r"GTX 16|RTX|TU1|GA1|AD1|GB2", gpu, re.I):
        return [
            "nvidia-open-dkms",
            "nvidia-utils",
            "lib32-nvidia-utils",
            "libva-nvidia-driver",
        ]

    # Maxwell, Pascal, Volta: legacy 580xx
    if re.search(
        r"GTX (75|9|10)|GM[0-9]|GP[0-9]|GV1|TITAN (X|V)|MX1[0-9]{2}",
        gpu,
        re.I,
    ):
        return [
            "nvidia-580xx-dkms",
            "nvidia-580xx-utils",
            "lib32-nvidia-580xx-utils",
        ]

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


def _installation_allowed():
    """
    Comprueba si el módulo está habilitado y si el usuario seleccionó
    la opción en la interfaz.
    """
    conf = libcalamares.job.configuration

    if not conf.get("enabled", True):
        return False

    chooser_id = conf.get("packagechooserId", "")
    if chooser_id:
        key = "packagechooser_" + chooser_id
        choice = libcalamares.globalstorage.value(key)
        # Si no existe la clave o está vacía, el usuario no lo seleccionó.
        if not choice:
            return False

    return True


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

    gpu = _detect_nvidia()
    if not gpu:
        libcalamares.utils.debug(
            "nvidiadrivers: no se detectó GPU NVIDIA"
        )
        return None

    packages = _driver_packages(gpu)
    if not packages:
        libcalamares.utils.warning(
            "nvidiadrivers: GPU NVIDIA sin driver compatible: " + gpu
        )
        return None

    root = libcalamares.globalstorage.value("rootMountPoint")
    if not root:
        return ("nvidiadrivers", "rootMountPoint no está definido")

    headers = _kernel_headers(root)

    try:
        # Instalar primero las cabeceras para que DKMS pueda compilar
        # el módulo aunque el kernel no sea el de por defecto.
        check_target_env_call(
            ["pacman", "-S", "--noconfirm", "--needed"] + headers
        )
        check_target_env_call(
            ["pacman", "-S", "--noconfirm", "--needed"] + packages
        )
        _write_configs(root)

        if libcalamares.job.configuration.get(
            "regenerateInitramfs", True
        ):
            check_target_env_call(["mkinitcpio", "-P"])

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
