# USBTV Boot para cargadores U-Boot: elige el perfil del pendrive segun la arquitectura del procesador que arranca.
# Lo ejecuta el "distro boot" de U-Boot al encontrar /boot.scr en la primera particion del USB (sin escribir nada en el equipo).
echo "USBTV Boot: arch=${arch} cpu=${cpu} placa=${board} soc=${soc}"
# U-Boot de 64 bits informa arch=arm y cpu=armv8
if test "${cpu}" = "armv8" || test "${arch}" = "arm64"; then setenv usbtv_perfil aarch64; setenv usbtv_cmd booti; setenv usbtv_con ttyAMA0
  # kernel arm64 comprimido (gzip): booti lo descomprime; direcciones con espacio para el Image de ~60 MB
  setenv ramdisk_addr_r 0x48000000; setenv kernel_comp_addr_r 0x4c000000; setenv kernel_comp_size 0x4000000
else setenv usbtv_perfil armv7; setenv usbtv_cmd bootz; setenv usbtv_con ttyAMA0; fi
setenv usbtv_extra ""
if test -e ${devtype} ${devnum}:${distro_bootpart} /usbtv/prueba; then setenv usbtv_extra "usbtv.prueba=1"; fi
echo "USBTV Boot: perfil ${usbtv_perfil}"
load ${devtype} ${devnum}:${distro_bootpart} ${kernel_addr_r} /perfiles/${usbtv_perfil}/kernel.img || exit
load ${devtype} ${devnum}:${distro_bootpart} ${ramdisk_addr_r} /perfiles/${usbtv_perfil}/initrd.img || exit
setenv usbtv_rd ${filesize}
setenv bootargs "console=${usbtv_con} loglevel=4 usbtv.perfil=${usbtv_perfil} ${usbtv_extra}"
# el arbol de dispositivos (DTB) que entrega el firmware queda en zona reservada: se copia a fdt_addr_r
echo "USBTV Boot: kernel_addr_r=${kernel_addr_r} ramdisk_addr_r=${ramdisk_addr_r} fdt_addr=${fdt_addr} fdt_addr_r=${fdt_addr_r}"
if test -n "${fdt_addr_r}"; then setenv usbtv_fdt ${fdt_addr_r}; else setexpr usbtv_fdt ${ramdisk_addr_r} - 0x100000; fi
fdt move ${fdtcontroladdr} ${usbtv_fdt} 0x100000
echo "USBTV Boot: arrancando kernel (DTB en ${usbtv_fdt})"
${usbtv_cmd} ${kernel_addr_r} ${ramdisk_addr_r}:${usbtv_rd} ${usbtv_fdt}
