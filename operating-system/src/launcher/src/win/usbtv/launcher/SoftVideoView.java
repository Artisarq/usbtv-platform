package win.usbtv.launcher;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ImageFormat;
import android.graphics.Paint;
import android.graphics.Rect;
import android.media.Image;
import android.media.ImageReader;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Handler;
import android.os.HandlerThread;
import android.view.View;
import java.nio.ByteBuffer;

/**
 * Reproductor con composicion por software.
 * Motivo (diagnostico USBTV OS 0.4.0): en equipos sin GPU utilizable el compositor (ANGLE/SwiftShader) no sabe
 * mostrar cuadros YV12 ("Unknown pixelFormat: 842094169. Treating as RGB8") y la pantalla queda negra aunque el
 * decodificador funcione. Aqui MediaPlayer (HLS incluido) decodifica hacia un ImageReader YV12; cada cuadro se
 * convierte a RGB (BT.601) en la CPU y se dibuja como Bitmap, que cualquier compositor sabe mostrar.
 */
public class SoftVideoView extends View {
    public interface Listener { void onPrepared(int w, int h); void onError(int what, int extra); void onFrame(long n); }

    private MediaPlayer mp;
    private ImageReader reader;
    private HandlerThread thread;
    private Handler bg;
    private Bitmap bmp;
    private int[] argb;
    private final Paint paint = new Paint(Paint.FILTER_BITMAP_FLAG);
    private final Rect dst = new Rect();
    private Listener listener;
    private volatile long frames;

    public SoftVideoView(Context c) { super(c); setBackgroundColor(Color.BLACK); }

    public void setListener(Listener l) { listener = l; }
    public long frames() { return frames; }

    public void play(Context ctx, Uri uri) {
        stop();
        frames = 0;
        thread = new HandlerThread("usbtv-video"); thread.start(); bg = new Handler(thread.getLooper());
        mp = new MediaPlayer();
        mp.setOnErrorListener(new MediaPlayer.OnErrorListener() {
            public boolean onError(MediaPlayer m, int what, int extra) { if (listener != null) listener.onError(what, extra); return true; }
        });
        mp.setOnPreparedListener(new MediaPlayer.OnPreparedListener() {
            public void onPrepared(MediaPlayer m) {
                int w = m.getVideoWidth(), h = m.getVideoHeight();
                if (w > 0 && h > 0) {
                    reader = ImageReader.newInstance(w, h, ImageFormat.YV12, 8);
                    reader.setOnImageAvailableListener(new ImageReader.OnImageAvailableListener() {
                        public void onImageAvailable(ImageReader r) {
                            if (++available % 100 == 1) android.util.Log.i("USBTV", "cuadros recibidos: " + available);
                            frame(r);
                        }
                    }, bg);
                    m.setSurface(reader.getSurface());
                }
                if (listener != null) listener.onPrepared(w, h);
                m.start();
            }
        });
        try { mp.setDataSource(ctx, uri); mp.prepareAsync(); }
        catch (Exception e) { if (listener != null) listener.onError(1, -1004); }
    }

    private int errors;
    private byte[] yb, ub, vb;

    private static byte[] copy(ByteBuffer b, byte[] dst) {
        int n = b.remaining();
        if (dst == null || dst.length < n) dst = new byte[n];
        b.get(dst, 0, n);
        return dst;
    }
    private long available;

    private void frame(ImageReader r) {
        Image img = null;
        try {
            img = r.acquireLatestImage();
            if (img == null) return;
            long t0 = android.os.SystemClock.uptimeMillis();
            int w = img.getWidth(), h = img.getHeight();
            Image.Plane[] p = img.getPlanes();
            // android.media.Image entrega YUV siempre como Y, U (Cb), V (Cr), tambien para YV12 (comprobado en QEMU: con 1=V los colores rojo y azul salian invertidos)
            ByteBuffer y = p[0].getBuffer(), u = p[1].getBuffer(), v = p[2].getBuffer();
            int ys = p[0].getRowStride(), cs = p[1].getRowStride(), cps = p[1].getPixelStride();
            // copia en bloque a arreglos: leer pixel a pixel desde ByteBuffer tarda ~1,7 s por cuadro en QEMU (medido)
            yb = copy(y, yb); ub = copy(u, ub); vb = copy(v, vb);
            if (argb == null || argb.length != w * h) { argb = new int[w * h]; }
            final byte[] Yb = yb, Ub = ub, Vb = vb; final int[] out = argb;
            for (int j = 0; j < h; j++) {
                int yo = j * ys, co = (j >> 1) * cs, o = j * w;
                for (int i = 0; i < w; i += 2) {
                    int ci = co + (i >> 1) * cps;
                    int U = (Ub[ci] & 0xff) - 128, V = (Vb[ci] & 0xff) - 128;
                    int rv = 1634 * V, gv = -833 * V - 400 * U, bu = 2066 * U;
                    for (int k = 0; k < 2 && i + k < w; k++) {
                        int Y = (Yb[yo + i + k] & 0xff) - 16;
                        int c = 1192 * (Y < 0 ? 0 : Y);
                        int R = (c + rv) >> 10, G = (c + gv) >> 10, B = (c + bu) >> 10;
                        R = R < 0 ? 0 : (R > 255 ? 255 : R); G = G < 0 ? 0 : (G > 255 ? 255 : G); B = B < 0 ? 0 : (B > 255 ? 255 : B);
                        out[o + i + k] = 0xff000000 | (R << 16) | (G << 8) | B;
                    }
                }
            }
            synchronized (this) {
                if (bmp == null || bmp.getWidth() != w || bmp.getHeight() != h) bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
                bmp.setPixels(argb, 0, w, 0, 0, w, h);
            }
            frames++;
            if (frames % 50 == 1) android.util.Log.i("USBTV", "conversion " + w + "x" + h + ": " + (android.os.SystemClock.uptimeMillis() - t0) + " ms");
            if (listener != null) listener.onFrame(frames);
            postInvalidate();
        } catch (Exception e) {
            // un cuadro defectuoso no detiene la reproduccion; se registran los primeros errores para diagnostico
            if (errors++ < 5) android.util.Log.w("USBTV", "cuadro descartado: " + e);
        } finally {
            if (img != null) img.close();
        }
    }

    @Override protected void onDraw(Canvas c) {
        super.onDraw(c);
        synchronized (this) {
            if (bmp == null) return;
            int vw = getWidth(), vh = getHeight(), bw = bmp.getWidth(), bh = bmp.getHeight();
            float s = Math.min(vw / (float) bw, vh / (float) bh);
            int dw = (int) (bw * s), dh = (int) (bh * s);
            dst.set((vw - dw) / 2, (vh - dh) / 2, (vw + dw) / 2, (vh + dh) / 2);
            c.drawBitmap(bmp, null, dst, paint);
        }
    }

    public void stop() {
        if (mp != null) { try { mp.stop(); } catch (Exception e) {} mp.release(); mp = null; }
        if (reader != null) { reader.close(); reader = null; }
        if (thread != null) { thread.quitSafely(); thread = null; }
        synchronized (this) { bmp = null; }
        invalidate();
    }
}
