; USBTV demo de arranque (sistema invitado del Laboratorio Wasm de NotBrowser).
; Programa propio, licencia MIT (USBTV). 512 bytes en modo real x86, arranca desde un disquete virtual.
; Muestra un texto, cuenta segundos con el reloj del BIOS y repite las teclas que recibe.
; NO es un sistema operativo de uso general: sirve para medir el costo de la emulación v86 dentro de NotBrowser.
bits 16
org 0x7c00
start:
    cli
    xor ax, ax
    mov ds, ax
    mov es, ax
    mov ss, ax
    mov sp, 0x7c00
    sti
    mov ax, 0x0003          ; modo texto 80x25
    int 0x10
    mov si, banner
    call puts
.loop:
    mov ah, 0x01            ; ¿hay tecla?
    int 0x16
    jz .tick
    mov ah, 0x00
    int 0x16
    mov ah, 0x0e
    int 0x10                ; eco de la tecla
.tick:
    xor ah, ah              ; ticks del BIOS (18,2 por segundo)
    int 0x1a
    cmp dx, [last]
    je .loop
    mov [last], dx
    inc word [ticks]
    mov ax, [ticks]
    xor dx, dx
    mov bx, 18
    div bx
    or dx, dx
    jnz .loop
    ; cada ~1 s: escribe el contador en la fila 6
    push ax
    mov ah, 0x02
    xor bh, bh
    mov dx, 0x0600
    int 0x10
    mov si, secs
    call puts
    pop ax
    call putnum
    jmp .loop

puts:                       ; DS:SI -> pantalla (teletipo)
    lodsb
    or al, al
    jz .done
    mov ah, 0x0e
    xor bh, bh
    int 0x10
    jmp puts
.done:
    ret

putnum:                     ; AX en decimal
    mov cx, 0
    mov bx, 10
.d1:
    xor dx, dx
    div bx
    push dx
    inc cx
    or ax, ax
    jnz .d1
.d2:
    pop ax
    add al, '0'
    mov ah, 0x0e
    int 0x10
    loop .d2
    mov al, ' '
    int 0x10
    ret

banner: db "USBTV demo de arranque - invitado v86", 13, 10
        db "Programa propio de 512 bytes en modo real x86 (MIT).", 13, 10
        db "No es Windows ni un sistema de uso general.", 13, 10, 13, 10
        db "Escriba algo:", 13, 10, 0
secs:   db "Segundos emulados: ", 0
last:   dw 0
ticks:  dw 0
times 510-($-$$) db 0
dw 0xaa55
