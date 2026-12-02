# USBTV - Preparar USB (Windows)
#
# Que hace:
#   1. Descarga Rufus (version fijada en preparar.json) desde su repositorio oficial y comprueba su SHA-256.
#      Si no coincide, lo borra y se detiene.
#   2. Descarga la imagen de USBTV OS y comprueba su SHA-256 (o usa -Imagen si ya la tiene).
#   3. Busca pendrives USB conectados y descarta discos internos, de arranque o del sistema.
#   4. Abre Rufus con la imagen ya cargada. Rufus no se puede automatizar del todo por linea de comandos:
#      la persona elige el pendrive en Rufus y pulsa EMPEZAR, y Rufus pide confirmar que se borrara ese disco.
#      Rufus tampoco lista el disco del sistema ni el disco desde el que se ejecuta (src/dev.c de Rufus 4.16).
#
# No formatea nada por su cuenta. Rufus es GPL-3.0; se descarga sin modificar desde github.com/pbatard/rufus.
# Uso: doble clic en Preparar-USBTV.cmd, o:  powershell -ExecutionPolicy Bypass -File preparar-usbtv.ps1 [-Imagen RUTA]

[CmdletBinding()]
param(
    [string]$Imagen,
    [string]$Manifiesto = (Join-Path (Split-Path -Parent $PSScriptRoot) 'preparar.json'),
    [string]$Cache = (Join-Path $env:LOCALAPPDATA 'USBTV'),
    [double]$MaxGB = 256,
    [switch]$SoloRevisar   # verifica descargas y lista discos, pero no abre Rufus (para pruebas)
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Detener([string]$motivo) {
    Write-Host ''
    Write-Host "BLOQUEADO: $motivo" -ForegroundColor Red
    Write-Host 'No se toco ningun disco.'
    exit 4
}

function Hash([string]$ruta) { (Get-FileHash -Algorithm SHA256 -LiteralPath $ruta).Hash.ToLowerInvariant() }

function Obtener([string]$url, [string]$destino, [string]$sha) {
    if ((Test-Path -LiteralPath $destino) -and ((Hash $destino) -eq $sha)) {
        Write-Host "Ya descargado y verificado: $destino"
        return
    }
    Write-Host "Descargando $url"
    $tmp = "$destino.part"
    try {
        $ProgressPreference = 'SilentlyContinue'   # la barra de progreso de PowerShell 5 hace la descarga muy lenta
        Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
    } catch {
        Detener "no se pudo descargar $url ($($_.Exception.Message))."
    }
    if ((Hash $tmp) -ne $sha) {
        Remove-Item -LiteralPath $tmp -Force
        Detener "el archivo descargado de $url no coincide con el SHA-256 publicado; se borro."
    }
    Move-Item -LiteralPath $tmp -Destination $destino -Force
    Write-Host "Verificado (SHA-256 $sha)"
}

# Devuelve los discos aptos y los excluidos con su motivo. Recibe objetos con las propiedades de Get-Disk
# para poder probarlo con discos simulados.
function Clasificar-Discos($discos, [long]$tamImagen, [double]$maxGB) {
    $aptos = @(); $excluidos = @()
    foreach ($d in $discos) {
        $motivo = $null
        if ($d.IsSystem -or $d.IsBoot) { $motivo = 'disco del sistema o de arranque' }
        elseif ("$($d.BusType)" -ne 'USB') { $motivo = "no esta conectado por USB ($($d.BusType))" }
        elseif ([long]$d.Size -lt $tamImagen) { $motivo = ('muy pequeno ({0:N1} GB)' -f ($d.Size / 1e9)) }
        elseif ([double]$d.Size -gt $maxGB * 1e9) { $motivo = ('{0:N0} GB: parece un disco externo, no un pendrive' -f ($d.Size / 1e9)) }
        if ($motivo) { $excluidos += [pscustomobject]@{ Disco = $d; Motivo = $motivo } } else { $aptos += $d }
    }
    return [pscustomobject]@{ Aptos = $aptos; Excluidos = $excluidos }
}

function Main {
    if ($env:OS -ne 'Windows_NT') { Detener 'este asistente es para Windows. En macOS o Linux use preparar-usbtv.command o preparar-usbtv.sh.' }
    if (-not (Test-Path -LiteralPath $Manifiesto)) { Detener "no se encontro $Manifiesto" }
    $man = Get-Content -LiteralPath $Manifiesto -Raw -Encoding UTF8 | ConvertFrom-Json
    New-Item -ItemType Directory -Force -Path $Cache | Out-Null

    Write-Host "USBTV - Preparar USB (USBTV OS $($man.version))"
    Write-Host 'AVISO: esta version solo se probo en emulacion (QEMU), no en un PC real.' -ForegroundColor Yellow
    Write-Host ''

    $rufus = Join-Path $Cache ("rufus-{0}.exe" -f $man.rufus.version)
    Obtener $man.rufus.url $rufus $man.rufus.sha256

    if ($Imagen) {
        if ((Hash $Imagen) -notin @($man.imagen.sha256_comprimida, $man.imagen.sha256_img)) {
            Detener 'la imagen indicada no coincide con ningun SHA-256 publicado.'
        }
        $img = (Resolve-Path -LiteralPath $Imagen).Path
    } else {
        $img = Join-Path $Cache $man.imagen.archivo
        Obtener $man.imagen.url $img $man.imagen.sha256_comprimida
    }

    while ($true) {
        $r = Clasificar-Discos (Get-Disk) ([long]$man.imagen.bytes_img) $MaxGB
        foreach ($e in $r.Excluidos) { Write-Host ("  excluido: disco {0} {1} - {2}" -f $e.Disco.Number, $e.Disco.FriendlyName, $e.Motivo) }
        if ($r.Aptos.Count -gt 0) { break }
        Write-Host ''
        $t = Read-Host 'No hay ningun pendrive apto conectado. Conecte uno y pulse Enter (o escriba S para salir)'
        if ($t -match '^[sS]') { Detener 'cancelado.' }
    }
    Write-Host ''
    Write-Host 'Pendrives aptos:'
    foreach ($d in $r.Aptos) { Write-Host ("  {0} ({1:N1} GB)" -f $d.FriendlyName, ($d.Size / 1e9)) }
    Write-Host ''
    Write-Host 'Ahora se abre Rufus con la imagen de USBTV ya cargada:'
    Write-Host '  1. En "Dispositivo", elija el pendrive de la lista de arriba.'
    Write-Host '  2. Pulse EMPEZAR. Rufus avisara que se BORRARA TODO el pendrive; revise el nombre antes de aceptar.'
    Write-Host '  3. Al terminar, el pendrive arranca en un PC con BIOS/CSM (modo Legacy), no en UEFI puro.'
    if ($SoloRevisar) { Write-Host '(-SoloRevisar: Rufus no se abre)'; return }
    Read-Host 'Pulse Enter para abrir Rufus' | Out-Null
    # -g: modo ventana; -l es-ES: menus en espanol; -i: imagen preseleccionada. Rufus pide permisos de administrador.
    Start-Process -FilePath $rufus -ArgumentList @('-g', '-l', 'es-ES', '-i', ('"{0}"' -f $img)) | Out-Null
}

if ($MyInvocation.InvocationName -ne '.') { Main }
