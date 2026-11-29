package win.usbtv.launcher;

import android.app.Activity;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.media.MediaPlayer;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.VideoView;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.net.NetworkInterface;
import java.net.InetAddress;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;

/**
 * USBTV Launcher: pantalla de inicio (HOME) de USBTV OS. Interfaz para TV manejada solo con las flechas,
 * OK/Enter, Atras (Back/Esc/Retroceso) y CH+/CH- (Page Up/Down o teclas de canal del control remoto).
 */
public class MainActivity extends Activity {
    static final String VERSION = "0.4.1"; // respaldo; lo que se muestra es ro.usbtv.version de la imagen
    /** Clave publica Ed25519 de LABORATORIO (no productiva). Se reemplaza al generar la clave productiva. */
    static final String[] PUBKEYS = {"@@USBTV_PUBKEY@@"};
    static final int BG = 0xFF0B1220, PANEL = 0xFF131C2E, ACCENT = 0xFF22D3EE, TXT = 0xFFE5E7EB, DIM = 0xFF94A3B8;
    static final String[] MENU = {"TV en vivo", "Listas USBTV", "Diagnostico", "Actualizaciones", "Acerca de"};

    final Handler ui = new Handler();
    ListView menu, channels;
    FrameLayout content;
    TextView status, clock, info;
    VideoView video;
    SoftVideoView soft;
    boolean softRender;
    TextView osd;
    final List<M3U.Channel> all = new ArrayList<M3U.Channel>();
    ArrayAdapter<M3U.Channel> chAdapter;
    ListManager.Result last;
    ListManager lm;
    int playing = -1;
    String lastEvent = "inicio";

    static String prop(String k, String def) {
        try {
            Class<?> c = Class.forName("android.os.SystemProperties");
            String v = (String) c.getMethod("get", String.class, String.class).invoke(null, k, def);
            return v == null || v.length() == 0 ? def : v;
        } catch (Exception e) { return def; }
    }

    TextView tv(String s, int size, int color) {
        TextView t = new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color); return t;
    }

    StateListDrawable focusBg() {
        StateListDrawable d = new StateListDrawable();
        GradientDrawable f = new GradientDrawable(); f.setColor(0xFF1E3A5F); f.setStroke(3, ACCENT); f.setCornerRadius(10);
        d.addState(new int[]{android.R.attr.state_focused}, f);
        d.addState(new int[]{android.R.attr.state_selected}, f);
        d.addState(new int[]{android.R.attr.state_activated}, f);
        d.addState(new int[]{}, new ColorDrawable(Color.TRANSPARENT));
        return d;
    }

    ListView list(ArrayAdapter<?> a) {
        ListView l = new ListView(this);
        l.setAdapter(a); l.setSelector(focusBg()); l.setDivider(new ColorDrawable(Color.TRANSPARENT)); l.setDividerHeight(6);
        l.setItemsCanFocus(false); l.setFocusable(true);
        return l;
    }

    <T> ArrayAdapter<T> adapter(List<T> items, final int size) {
        return new ArrayAdapter<T>(this, android.R.layout.simple_list_item_1, items) {
            @Override public View getView(int p, View v, ViewGroup g) {
                TextView t = (TextView) super.getView(p, v, g);
                t.setTextColor(TXT); t.setTextSize(size); t.setPadding(24, 14, 24, 14); return t;
            }
        };
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        lm = new ListManager(getFilesDir(), prop("persist.usbtv.lists_base", prop("ro.usbtv.lists_base", ListManager.DEFAULT_BASE)), PUBKEYS);

        FrameLayout root = new FrameLayout(this); root.setBackgroundColor(BG);
        LinearLayout col = new LinearLayout(this); col.setOrientation(LinearLayout.VERTICAL); col.setPadding(40, 28, 40, 20);
        LinearLayout top = new LinearLayout(this); top.setGravity(Gravity.CENTER_VERTICAL);
        TextView logo = tv("USBTV", 34, ACCENT); logo.setTypeface(Typeface.DEFAULT_BOLD);
        TextView os = tv("  OS " + prop("ro.usbtv.version", VERSION) + "  ·  Android " + Build.VERSION.RELEASE + "  ·  " + System.getProperty("os.arch"), 16, DIM);
        clock = tv("", 22, TXT); clock.setGravity(Gravity.RIGHT);
        top.addView(logo); top.addView(os, new LinearLayout.LayoutParams(0, -2, 1)); top.addView(clock);
        col.addView(top);
        status = tv("Cargando listas...", 15, DIM); status.setPadding(0, 6, 0, 16);
        col.addView(status);

        LinearLayout body = new LinearLayout(this);
        List<String> m = new ArrayList<String>(); Collections.addAll(m, MENU);
        menu = list(adapter(m, 22));
        LinearLayout.LayoutParams mp = new LinearLayout.LayoutParams(330, -1); mp.rightMargin = 24;
        GradientDrawable pb = new GradientDrawable(); pb.setColor(PANEL); pb.setCornerRadius(16);
        menu.setBackground(pb); menu.setPadding(12, 12, 12, 12);
        body.addView(menu, mp);
        content = new FrameLayout(this);
        GradientDrawable cb = new GradientDrawable(); cb.setColor(PANEL); cb.setCornerRadius(16);
        content.setBackground(cb); content.setPadding(16, 16, 16, 16);
        body.addView(content, new LinearLayout.LayoutParams(0, -1, 1));
        col.addView(body, new LinearLayout.LayoutParams(-1, 0, 1));
        TextView help = tv("Flechas: moverse   OK: elegir   Atras: volver   CH+/CH-: cambiar canal", 14, DIM);
        help.setPadding(0, 12, 0, 0);
        col.addView(help);
        root.addView(col);

        channels = list(chAdapter = adapter(all, 20));
        info = tv("", 18, TXT); info.setLineSpacing(4, 1.1f);

        video = new VideoView(this); video.setVisibility(View.GONE);  // sin fondo: un fondo opaco tapa la Surface del video
        root.addView(video, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        // Composicion por software cuando el sistema no tiene GPU (EGL ANGLE/SwiftShader no muestra YV12).
        // persist.usbtv.video_render = soft | surface | auto (por defecto)
        String vr = prop("persist.usbtv.video_render", "auto");
        softRender = vr.equals("soft") || (vr.equals("auto") && prop("ro.hardware.egl", "").equals("angle"));
        soft = new SoftVideoView(this); soft.setVisibility(View.GONE);
        root.addView(soft, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        soft.setListener(new SoftVideoView.Listener() {
            public void onPrepared(final int w, final int h) { ui.post(new Runnable() { public void run() {
                lastEvent = "reproduciendo " + w + "x" + h + " (composicion por software)"; osd(lastEvent); } }); }
            public void onError(final int what, final int extra) { ui.post(new Runnable() { public void run() { playError(what, extra); } }); }
            public void onFrame(long n) { if (n == 1 || n % 100 == 0) android.util.Log.i("USBTV", "cuadros mostrados: " + n); }
        });
        osd = tv("", 24, Color.WHITE); osd.setBackgroundColor(0xAA000000); osd.setPadding(30, 16, 30, 16); osd.setVisibility(View.GONE);
        FrameLayout.LayoutParams op = new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.LEFT); op.leftMargin = 40; op.topMargin = 30;
        root.addView(osd, op);
        setContentView(root);

        menu.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> p, View v, int i, long id) { show(i); }
            public void onNothingSelected(AdapterView<?> p) {}
        });
        menu.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { show(i); if (i == 0) channels.requestFocus(); }
        });
        channels.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { play(i); }
        });
        video.setOnErrorListener(new MediaPlayer.OnErrorListener() {
            public boolean onError(MediaPlayer mp, int what, int extra) { playError(what, extra); return true; }
        });
        video.setOnPreparedListener(new MediaPlayer.OnPreparedListener() {
            public void onPrepared(MediaPlayer mp) { lastEvent = "reproduciendo " + mp.getVideoWidth() + "x" + mp.getVideoHeight(); osd(lastEvent); }
        });
        menu.requestFocus(); menu.setSelection(0); show(0);
        tick(); refresh();
    }

    void tick() {
        clock.setText(new SimpleDateFormat("HH:mm").format(new Date()));
        ui.postDelayed(new Runnable() { public void run() { tick(); } }, 15000);
    }

    void refresh() {
        new Thread(new Runnable() { public void run() {
            final ListManager.Result r = lm.refresh();
            ui.post(new Runnable() { public void run() { applyLists(r); } });
        }}).start();
        // actualizacion automatica cada 6 horas
        ui.postDelayed(new Runnable() { public void run() { refresh(); } }, 6L * 3600 * 1000);
    }

    void applyLists(ListManager.Result r) {
        last = r; all.clear();
        for (List<M3U.Channel> l : r.channels.values()) all.addAll(l);
        chAdapter.notifyDataSetChanged();
        status.setText("Listas: " + r.indexState + "  ·  " + all.size() + " canales  ·  red: " + net());
        int sel = menu.getSelectedItemPosition(); if (sel < 0) sel = 0; if (sel <= 2) show(sel);
    }

    String net() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE);
            NetworkInfo ni = cm.getActiveNetworkInfo();
            return ni != null && ni.isConnected() ? ni.getTypeName() + " conectada" : "sin conexion";
        } catch (Exception e) { return "desconocida"; }
    }

    static String file(String p) {
        try { BufferedReader r = new BufferedReader(new FileReader(p)); StringBuilder s = new StringBuilder(); String l;
            while ((l = r.readLine()) != null) s.append(l).append('\n'); r.close(); return s.toString().trim();
        } catch (Exception e) { return "(no disponible)"; }
    }

    String ips() {
        StringBuilder s = new StringBuilder();
        try { for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces()))
            for (InetAddress a : Collections.list(n.getInetAddresses()))
                if (!a.isLoopbackAddress() && a.getAddress().length == 4) s.append(n.getName()).append(' ').append(a.getHostAddress()).append("  ");
        } catch (Exception e) { /* sin interfaces */ }
        return s.length() == 0 ? "ninguna" : s.toString();
    }

    void show(int i) {
        content.removeAllViews();
        if (i == 0) {
            if (all.isEmpty()) { info.setText("No hay canales.\n\nLas listas oficiales de usbtv.win solo publican canales verificados y con autorizacion documentada. Si no hay ninguno, la lista queda vacia."); content.addView(info); }
            else content.addView(channels);
            return;
        }
        StringBuilder s = new StringBuilder();
        if (i == 1) {
            s.append("Origen: ").append(lm.base()).append("\n\n");
            if (last == null) s.append("Actualizando...");
            else { s.append("Indice: ").append(last.indexState).append(" (serial ").append(last.serial).append(")\n\n");
                for (String k : last.state.keySet()) s.append(k).append(".m3u: ").append(last.state.get(k)).append("  ·  ").append(last.channels.get(k).size()).append(" canales\n"); }
        } else if (i == 2) {
            Runtime rt = Runtime.getRuntime();
            s.append("Kernel: ").append(System.getProperty("os.version")).append("  ").append(System.getProperty("os.arch")).append('\n');
            s.append("Android: ").append(Build.VERSION.RELEASE).append(" (API ").append(Build.VERSION.SDK_INT).append(")  ").append(Build.FINGERPRINT).append('\n');
            s.append("USBTV OS: ").append(prop("ro.usbtv.version", "?")).append("  build ").append(prop("ro.usbtv.build", "?")).append('\n');
            s.append("Memoria: ").append(file("/proc/meminfo").split("\n")[0]).append('\n');
            s.append("CPU: ").append(Runtime.getRuntime().availableProcessors()).append(" nucleos\n");
            s.append("Red: ").append(net()).append("  ·  IP: ").append(ips()).append('\n');
            s.append("Ranura de arranque: ").append(prop("ro.boot.usbtv_slot", "?")).append("  (").append(file("/usbtv/boot/slot.env").replace('\n', ' ')).append(")\n");
            s.append("Ultimo evento: ").append(lastEvent).append('\n');
            s.append("Pantalla: ").append(getResources().getDisplayMetrics().widthPixels).append('x').append(getResources().getDisplayMetrics().heightPixels);
        } else if (i == 3) {
            s.append("Version instalada: ").append(prop("ro.usbtv.version", VERSION)).append("\n\n");
            s.append("Las actualizaciones del sistema llegan como imagen firmada (manifiesto + SHA-256 + Ed25519).\n");
            s.append("Se escriben en la ranura inactiva del pendrive; si el nuevo sistema no arranca 3 veces, se vuelve solo a la version anterior.\n\n");
            s.append("Registro:\n").append(file("/usbtv/boot/update.log"));
        } else {
            s.append("USBTV OS ").append(prop("ro.usbtv.version", VERSION)).append(" - distribucion Android reducida para TV.\n\n");
            s.append("Base: AOSP 12 (binarios del proyecto redroid, Apache-2.0) + kernel Linux.\n");
            s.append("Estado: prototipo de laboratorio. Probado solo en emulacion (QEMU). Ningun televisor real verificado.\n");
            s.append("Listas: solo ").append(ListManager.DEFAULT_BASE).append(" (en laboratorio puede apuntar a un servidor local).");
        }
        ScrollView sv = new ScrollView(this); info.setText(s.toString());
        if (info.getParent() != null) ((ViewGroup) info.getParent()).removeView(info);
        sv.addView(info); content.addView(sv);
    }

    void playError(int what, int extra) {
        if (playing >= 0 && playing < all.size()) { all.get(playing).unavailable = true; chAdapter.notifyDataSetChanged(); }
        osd("Canal no disponible (error " + what + "/" + extra + ")"); lastEvent = "error de reproduccion " + what + "/" + extra;
        ui.postDelayed(new Runnable() { public void run() { stop(); } }, 2500);
    }

    void osd(String s) { osd.setText(s); osd.setVisibility(View.VISIBLE); osd.bringToFront(); }

    void play(int i) {
        if (all.isEmpty()) return;
        i = (i + all.size()) % all.size(); playing = i;
        M3U.Channel c = all.get(i);
        View v = softRender ? soft : video;
        v.setVisibility(View.VISIBLE); v.bringToFront();
        osd(c.name + "  (" + c.list + ")  cargando...");  // osd() lo deja delante del video
        lastEvent = "abriendo " + c.name;
        if (softRender) { soft.play(this, Uri.parse(c.url)); soft.requestFocus(); }
        else { video.setVideoURI(Uri.parse(c.url)); video.start(); video.requestFocus(); }
    }

    void stop() {
        if (playing < 0) return;
        if (softRender) { soft.stop(); soft.setVisibility(View.GONE); } else { video.stopPlayback(); video.setVisibility(View.GONE); }
        osd.setVisibility(View.GONE);
        int p = playing; playing = -1; channels.requestFocus(); channels.setSelection(p);
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getAction() != KeyEvent.ACTION_DOWN) return super.dispatchKeyEvent(e);
        int k = e.getKeyCode();
        boolean back = k == KeyEvent.KEYCODE_BACK || k == KeyEvent.KEYCODE_ESCAPE || k == KeyEvent.KEYCODE_DEL;
        if (playing >= 0) {
            if (back) { stop(); return true; }
            if (k == KeyEvent.KEYCODE_CHANNEL_UP || k == KeyEvent.KEYCODE_PAGE_UP || k == KeyEvent.KEYCODE_DPAD_UP) { play(playing + 1); return true; }
            if (k == KeyEvent.KEYCODE_CHANNEL_DOWN || k == KeyEvent.KEYCODE_PAGE_DOWN || k == KeyEvent.KEYCODE_DPAD_DOWN) { play(playing - 1); return true; }
            return true;
        }
        if (back) { if (!menu.hasFocus()) { menu.requestFocus(); return true; } return true; }
        if (k == KeyEvent.KEYCODE_DPAD_RIGHT && menu.hasFocus() && menu.getSelectedItemPosition() == 0 && !all.isEmpty()) { channels.requestFocus(); return true; }
        if (k == KeyEvent.KEYCODE_DPAD_LEFT && channels.hasFocus()) { menu.requestFocus(); return true; }
        return super.dispatchKeyEvent(e);
    }
}
