#!/system/bin/sh
# USBTV OS: aplica a /dev los permisos de ueventd.rc. Hace falta porque /dev es el devtmpfs del kernel
# y, sin SELinux, ueventd no corrige nodos que ya existen. Con "loop" queda revisando nodos nuevos
# (control remoto o teclado USB conectado despues del arranque).
fix() {
  for n in /dev/input/event* /dev/input/mice /dev/input/mouse*; do [ -c "$n" ] && chown root:input "$n" && chmod 0660 "$n"; done
  [ -c /dev/uinput ] && chown uhid:uhid /dev/uinput && chmod 0660 /dev/uinput
  for n in /dev/fb0 /dev/graphics/fb*; do [ -c "$n" ] && chown system:graphics "$n" && chmod 0660 "$n"; done
  for n in /dev/snd/*; do [ -c "$n" ] && chown system:audio "$n" && chmod 0660 "$n"; done
  for n in /dev/dri/*; do [ -c "$n" ] && chown root:graphics "$n" && chmod 0666 "$n"; done
  for n in /dev/rtc0; do [ -c "$n" ] && chown system:system "$n" && chmod 0640 "$n"; done
}
fix
[ "$1" = loop ] || exit 0
while true; do sleep 3; fix; done
