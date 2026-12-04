#!/bin/bash
# Genera el contenido de laboratorio de USBTV OS (va en /usbtv/media del pendrive). Todo es propio del proyecto:
# patron de prueba y tonos generados con ffmpeg, tarjetas de color con Pillow y la app ReSmart TV del proyecto.
# Uso: make_lab_media.sh DIR_SALIDA [APK_PROPIA]
set -euo pipefail
OUT=$1; APK=${2:-}
mkdir -p "$OUT"/{video,audio,imagenes,apps}
F="ffmpeg -hide_banner -loglevel error -y"
cd "$OUT"
$F -f lavfi -i testsrc=size=426x240:rate=25:duration=180 -f lavfi -i "sine=frequency=440:duration=180" -f lavfi -i "sine=frequency=880:duration=180" \
   -map 0 -map 1 -map 2 -c:v libx264 -profile:v baseline -pix_fmt yuv420p -g 50 -c:a aac -b:a 96k \
   -metadata:s:a:0 language=spa -metadata:s:a:1 language=eng -movflags +faststart video/usbtv-prueba-h264-aac.mp4
cat > video/usbtv-prueba-h264-aac.srt <<'S'
1
00:00:00,500 --> 00:00:04,000
USBTV 1.0 Alpha - subtitulo de prueba 1

2
00:00:04,500 --> 00:00:09,000
Contenido de laboratorio generado por el proyecto

3
00:00:10,000 --> 00:00:19,000
Pista de audio: 440 Hz (spa) o 880 Hz (eng)
S
$F -f lavfi -i testsrc=size=426x240:rate=25:duration=90 -f lavfi -i "sine=frequency=660:duration=90" -c:v libx264 -profile:v main -pix_fmt yuv420p -c:a aac -b:a 96k video/usbtv-prueba-h264.mkv
$F -f lavfi -i testsrc=size=426x240:rate=25:duration=15 -f lavfi -i "sine=frequency=550:duration=15" -c:v mpeg4 -q:v 5 -c:a libmp3lame -b:a 96k video/usbtv-prueba-mpeg4.avi
$F -f lavfi -i "sine=frequency=523:duration=12" -c:a libmp3lame -b:a 128k -metadata title="USBTV tono de prueba" audio/usbtv-tono-523hz.mp3
$F -f lavfi -i "sine=frequency=659:duration=12" -c:a aac -b:a 96k audio/usbtv-tono-659hz.aac
$F -f lavfi -i "sine=frequency=784:duration=12" -c:a aac -b:a 96k audio/usbtv-tono-784hz.m4a
python3 - <<'P'
from PIL import Image, ImageDraw, ImageFont
for ext, col in (("jpg", (14, 116, 144)), ("png", (124, 58, 237))):
    im = Image.new("RGB", (1280, 720), col); d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64); g = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
    except Exception:
        f = g = ImageFont.load_default()
    d.text((80, 240), "USBTV 1.0 Alpha", fill="white", font=f); d.text((80, 340), "Imagen de prueba %s (laboratorio)" % ext.upper(), fill="white", font=g)
    for i, c in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (0, 255, 255), (255, 0, 255), (255, 255, 255), (0, 0, 0)]):
        d.rectangle([80 + i * 140, 480, 200 + i * 140, 600], fill=c)
    im.save("imagenes/usbtv-prueba-%s.%s" % (ext, ext), quality=90)
P
[ -n "$APK" ] && cp "$APK" apps/ReSmartTV-0.1.apk
cat > LEEME.txt <<'T'
Contenido de laboratorio de USBTV 1.0 Alpha (edicion de laboratorio).
Todo fue generado por el proyecto USBTV con ffmpeg y Pillow (patron de prueba, tonos y tarjetas de color).
No es contenido de terceros. Sirve para probar el explorador de archivos y el reproductor multimedia.
apps/ReSmartTV-0.1.apk: aplicacion propia del proyecto (ReSmart TV), para probar la instalacion de APK.
T
find . -type f | sort
