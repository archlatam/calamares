#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# === This file is part of Calamares - <http://github.com/calamares> ===
#
#   Copyright 2014 - 2019, Philip Müller <philm@manjaro.org>
#   Copyright 2016, Artoo <artoo@manjaro.org>
#
#   Calamares is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
#
#   Calamares is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#   GNU General Public License for more details.
#
#   You should have received a copy of the GNU General Public License
#   along with Calamares. If not, see <http://www.gnu.org/licenses/>.

import json
import libcalamares
import subprocess
from shutil import copy2, copytree
from os import makedirs
from os.path import join, exists
from libcalamares.utils import target_env_process_output


SNAPPER_COREOS_ROOT_TEMPLATE = """# subvolume to snapshot
SUBVOLUME="/"

# filesystem type
FSTYPE="btrfs"

# btrfs qgroup for space aware cleanup algorithms
QGROUP=""

# fraction or absolute size of the filesystems space the snapshots may use
SPACE_LIMIT="0.5"

# fraction or absolute size of the filesystems space that should be free
FREE_LIMIT="0.2"

# users and groups allowed to work with config
ALLOW_USERS=""
ALLOW_GROUPS=""

# sync users and groups from ALLOW_USERS and ALLOW_GROUPS to .snapshots
# directory
SYNC_ACL="no"

# start comparing pre- and post-snapshot in background after creating
# post-snapshot
BACKGROUND_COMPARISON="yes"

# run daily number cleanup
NUMBER_CLEANUP="yes"

# limit for number cleanup
NUMBER_MIN_AGE="1800"
NUMBER_LIMIT="2-50"
NUMBER_LIMIT_IMPORTANT="4-15"

# create hourly snapshots
TIMELINE_CREATE="no"

# cleanup hourly snapshots after some time
TIMELINE_CLEANUP="yes"

# limits for timeline cleanup
TIMELINE_MIN_AGE="1800"
TIMELINE_LIMIT_HOURLY="5"
TIMELINE_LIMIT_DAILY="7"
TIMELINE_LIMIT_WEEKLY="0"
TIMELINE_LIMIT_MONTHLY="0"
TIMELINE_LIMIT_YEARLY="0"

# cleanup empty pre-post-pairs
EMPTY_PRE_POST_CLEANUP="yes"

# limits for empty pre-post-pair cleanup
EMPTY_PRE_POST_MIN_AGE="1800"
"""


def _run_target(command):
    """
    Ejecuta un comando dentro del sistema instalado
    y registra su salida en el log de Calamares.
    """
    def log_output(line):
        libcalamares.utils.debug("postcfg: " + line.rstrip())

    libcalamares.utils.debug(
        "postcfg: ejecutando " + " ".join(command)
    )

    try:
        target_env_process_output(command, log_output)
    except subprocess.CalledProcessError as e:
        libcalamares.utils.warning(
            "postcfg: falló (" + str(e.returncode) + "): "
            + " ".join(command)
        )
        return e.returncode

    return 0


class ConfigController:
    def __init__(self):
        self.__root = libcalamares.globalstorage.value("rootMountPoint")
        self.__keyrings = libcalamares.job.configuration.get('keyrings', [])

    @property
    def root(self):
        return self.__root

    @property
    def keyrings(self):
        return self.__keyrings

    def init_keyring(self):
        _run_target(["pacman-key", "--init"])

    def populate_keyring(self):
        _run_target(["pacman-key", "--populate"])

    def terminate(self, proc):
        _run_target(['killall', '-9', proc])

    def copy_file(self, file):
        if exists("/" + file):
            copy2("/" + file, join(self.root, file))

    def copy_folder(self, source, target):
        if exists("/" + source):
            copytree("/" + source, join(self.root, target),
                     symlinks=True, dirs_exist_ok=True)

    def find_xdg_directory(self, user, type):
        output = []
        target_env_process_output(
            ["su", "-lT", user, "xdg-user-dir", type], output
        )
        return output[0].strip()

    def is_btrfs_root(self) -> bool:
        """
        Checks if the root partition (/) is formatted with Btrfs.
        """
        partitions = libcalamares.globalstorage.value("partitions")

        if not partitions:
            return False

        for partition in partitions:
            if partition.get("mountPoint") == "/":
                return (partition.get("fs") or "").lower() == "btrfs"

        return False

    def is_ext4_root(self) -> bool:
        """
        Checks if the root partition (/) is formatted with ext4.
        """
        partitions = libcalamares.globalstorage.value("partitions")

        if not partitions:
            return False

        for partition in partitions:
            if partition.get("mountPoint") == "/":
                return partition.get("fs") == "ext4"

        return False

    def get_root_uuid(self):
        """
        Returns the UUID of the target root filesystem as seen from the host,
        matching the device Timeshift discovers with lsblk inside the chroot.
        """
        try:
            result = subprocess.run(
                ["findmnt", "-ln", "-o", "UUID", self.root],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                universal_newlines=True, check=True
            )
        except (OSError, subprocess.CalledProcessError) as e:
            libcalamares.utils.warning(
                "postcfg: no se pudo obtener el UUID de la raíz: " + str(e)
            )
            return None

        uuid = result.stdout.strip()
        if not uuid:
            libcalamares.utils.warning(
                "postcfg: findmnt no devolvió UUID para " + self.root
            )
            return None

        return uuid

    def ensure_snapper_coreos_root_template(self) -> str:
        """
        Writes the coreos-root Snapper template into the target so that
        'snapper create-config --template coreos-root' works without relying
        on any package installation hook. Returns the template content.
        """
        template_dir = join(self.root, "etc/snapper/config-templates")
        template_path = join(template_dir, "coreos-root")

        content = SNAPPER_COREOS_ROOT_TEMPLATE
        source = "/etc/calamares/scripts/coreos-root"
        if exists(source):
            try:
                with open(source, "r", encoding="utf-8") as f:
                    content = f.read()
            except OSError as e:
                libcalamares.utils.warning(
                    "postcfg: no se pudo leer la plantilla coreos-root: " + str(e)
                )

        try:
            makedirs(template_dir, exist_ok=True)
            with open(template_path, "w", encoding="utf-8") as f:
                f.write(content)
        except OSError as e:
            libcalamares.utils.warning(
                "postcfg: no se pudo escribir la plantilla coreos-root: " + str(e)
            )

        return content

    def configure_timeshift(self) -> None:
        """
        Configures Timeshift in RSYNC mode for an ext4 root, creates an initial
        snapshot and enables cronie for scheduled daily/weekly snapshots.
        """
        if not exists(join(self.root, "usr/bin/timeshift")):
            libcalamares.utils.warning("postcfg: Timeshift no está instalado")
            return

        uuid = self.get_root_uuid()
        if not uuid:
            return

        config_dir = join(self.root, "etc/timeshift")
        config_path = join(config_dir, "timeshift.json")
        default_path = join(config_dir, "default.json")

        config = {}
        if exists(default_path):
            try:
                with open(default_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
            except (OSError, ValueError) as e:
                libcalamares.utils.warning(
                    "postcfg: no se pudo leer default.json de Timeshift: " + str(e)
                )

        config.update({
            "backup_device_uuid": uuid,
            "do_first_run": "false",
            "btrfs_mode": "false",
            "include_btrfs_home_for_backup": "false",
            "include_btrfs_home_for_restore": "false",
            "stop_cron_emails": "true",
            "schedule_monthly": "false",
            "schedule_weekly": "true",
            "schedule_daily": "true",
            "schedule_hourly": "false",
            "schedule_boot": "false",
            "count_weekly": "3",
            "count_daily": "5",
        })

        try:
            makedirs(config_dir, exist_ok=True)
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2)
                f.write("\n")
        except OSError as e:
            libcalamares.utils.warning(
                "postcfg: no se pudo escribir timeshift.json: " + str(e)
            )
            return

        libcalamares.utils.debug("ext4 detectado. Configurando Timeshift...")
        _run_target([
            "timeshift", "--create", "--rsync", "--scripted", "--yes",
            "--snapshot-device", uuid,
            "--comments", "Instantánea inicial"
        ])
        _run_target(["systemctl", "enable", "cronie.service"])

    def run(self) -> None:

        bootloader = libcalamares.globalstorage.value("packagechooser_bootloader")

        # --- Snapper config ---
        if self.is_btrfs_root():
            libcalamares.utils.debug("Btrfs detected. Configuring Snapper...")


            if exists(join(self.root, "usr/bin/snapper")):

                template = self.ensure_snapper_coreos_root_template()
                config_path = join(self.root, "etc/snapper/configs/root")
                root_created = False

                if not exists(config_path):
                    _run_target([
                        "snapper", "--no-dbus", "-c", "root",
                        "create-config", "--template", "coreos-root", "/"
                    ])
                    root_created = True
                else:
                    try:
                        with open(config_path, "w", encoding="utf-8") as f:
                            f.write(template)
                    except OSError as e:
                        libcalamares.utils.warning(
                            "postcfg: no se pudo actualizar etc/snapper/configs/root: "
                            + str(e)
                        )

                if root_created:
                    _run_target([
                        "snapper", "--no-dbus", "-c", "root",
                        "create",
                        "--description", "Initial system snapshot",
                        "--cleanup-algorithm", "number"
                    ])

                _run_target(["systemctl", "enable", "--now", "snapper-cleanup.timer"])

                if exists(join(self.root, "usr/bin/grub-btrfsd")):
                    _run_target(["systemctl", "enable", "grub-btrfsd.service"])

                if bootloader == "limine" and exists(join(self.root, "usr/bin/limine-snapper-sync")):
                    _run_target(["systemctl", "enable", "limine-snapper-sync.service"])

                if bootloader == "grub" and exists(join(self.root, "usr/bin/grub-mkconfig")):
                    _run_target([
                        "grub-mkconfig", "-o", "/boot/grub/grub.cfg"
                    ])
                elif bootloader == "limine":
                    libcalamares.utils.debug("Limine detected, skipping GRUB config")
            else:
                libcalamares.utils.debug("Snapper not installed")
                return None
        else:
            libcalamares.utils.debug(
                "Non-Btrfs filesystem detected. Removing Snapper stack..."
            )
            _run_target([
                "sh", "-c",
                "pacman -Rns --noconfirm snapper snap-pac grub-btrfs btrfs-assistant limine-snapper-sync inotify-tools 2>/dev/null || true"
            ])

            if self.is_ext4_root():
                self.configure_timeshift()

        return None


def run():
    config = ConfigController()
    return config.run()
