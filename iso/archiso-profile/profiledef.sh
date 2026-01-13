#!/usr/bin/env bash
# Certificator archiso profile definition

iso_name="certificator"
iso_label="CERTIFICATOR"
iso_publisher="Certificator Project"
iso_application="Certificator Hardware Testing Suite"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso' 'netboot')
bootmodes=('bios.syslinux.mbr' 'bios.syslinux.eltorito'
           'uefi-ia32.grub.esp' 'uefi-x64.grub.esp'
           'uefi-ia32.grub.eltorito' 'uefi-x64.grub.eltorito')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/gshadow"]="0:0:400"
  ["/root"]="0:0:750"
  ["/root/.automated_script.sh"]="0:0:755"
  ["/usr/local/bin/certificator"]="0:0:755"
  ["/usr/local/bin/cert-verify"]="0:0:755"
)

