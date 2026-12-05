package win.usbtv.launcher;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.StatFs;
import android.os.StrictMode;
import android.provider.Settings;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.VideoView;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.net.URL;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.Date;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TimeZone;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * USBTV Launcher: pantalla de inicio (HOME) de USBTV OS. Interfaz para TV manejada con las flechas,
 * OK/Enter, Atras (Back/Esc), CH+/CH- (Page Up/Down) y teclas de color o letras del teclado.
 * Secciones: TV en vivo, Multimedia (explorador + reproductor), Aplicaciones, Listas, Configuracion,
 * Almacenamiento, Informacion del dispositivo, Diagnostico, Actualizaciones y Acerca de.
 */
public class MainActivity extends Activity {
    static final String VERSION = "1.0.0"; // respaldo; lo que se muestra es ro.usbtv.name / ro.usbtv.version de la imagen
    /** Clave publica Ed25519 que valida index.json de las listas. Se inyecta al compilar. */
    static final String[] PUBKEYS = {"@@USBTV_PUBKEY@@"};
    static final int BG = 0xFF0B1220, PANEL = 0xFF131C2E, ACCENT = 0xFF22D3EE, TXT = 0xFFE5E7EB, DIM = 0xFF94A3B8, WARN = 0xFFFBBF24;
    static final String[] MENU = {"TV en vivo", "Multimedia", "Aplicaciones", "Listas USBTV", "Configuracion",
            "Almacenamiento", "Informacion del dispositivo", "Diagnostico", "Actualizaciones", "Acerca de"};
    static final int S_TV = 0, S_MEDIA = 1, S_APPS = 2, S_LISTS = 3, S_SETTINGS = 4, S_STORAGE = 5, S_DEVICE = 6, S_DIAG = 7, S_UPDATES = 8, S_ABOUT = 9;
    static final Set<String> VIDEO_EXT = new HashSet<String>(Arrays.asList("mp4", "m4v", "mkv", "webm", "avi", "ts", "3gp", "mov"));
    static final Set<String> AUDIO_EXT = new HashSet<String>(Arrays.asList("mp3", "aac", "m4a", "ogg", "oga", "opus", "flac", "wav"));
    static final Set<String> IMAGE_EXT = new HashSet<String>(Arrays.asList("jpg", "jpeg", "png", "webp", "bmp", "gif"));
    static final String MEDIA_ROOT = "/usbtv/media";

    final Handler ui = new Handler();
    ListView menu, channels, files, apps, settingsList, storageList;
    FrameLayout content;
    TextView status, clock, info, header, osd, subs, banner;
    ImageView image;
    VideoView video;
    SoftVideoView soft;
    boolean softRender;
    AudioManager audio;
    SharedPreferences prefs;
    int section = 0;

    // TV en vivo
    final List<M3U.Channel> all = new ArrayList<M3U.Channel>();
    final List<M3U.Channel> shown = new ArrayList<M3U.Channel>();
    final List<String> filters = new ArrayList<String>();
    ArrayAdapter<M3U.Channel> chAdapter;
    int filter = 0; String query = "";
    ListManager.Result last;
    ListManager lm;
    int retries = 0;

    // reproduccion: 0 nada, 1 canal, 2 archivo de audio/video, 3 imagen
    int mode = 0;
    M3U.Channel playingCh; int playing = -1;
    final List<File> playlist = new ArrayList<File>(); int plIndex = -1;
    Srt srt; boolean subsOn = true;

    // explorador
    File cwd = null;
    final List<File> entries = new ArrayList<File>();
    final List<String> entryLabels = new ArrayList<String>();
    ArrayAdapter<String> filesAdapter;

    // aplicaciones
    final List<ResolveInfo> appInfos = new ArrayList<ResolveInfo>();
    final List<String> appLabels = new ArrayList<String>();
    ArrayAdapter<String> appsAdapter;

    final List<String> settingRows = new ArrayList<String>();
    ArrayAdapter<String> settingsAdapter;
    final List<String> storageRows = new ArrayList<String>();
    ArrayAdapter<String> storageAdapter;
    long resetArmed = 0;

    final List<String> errors = new ArrayList<String>();
    String lastEvent = "inicio";
    /** Evento visible para diagnostico y pruebas: se guarda y se registra en logcat (etiqueta USBTV). */
    void ev(String e) { lastEvent = e; android.util.Log.i("USBTV", e); }
    String lastNet = null;
    String netCheck = "(sin ejecutar)";

    static String prop(String k, String def) {
        try {
            Class<?> c = Class.forName("android.os.SystemProperties");
            String v = (String) c.getMethod("get", String.class, String.class).invoke(null, k, def);
            return v == null || v.length() == 0 ? def : v;
        } catch (Exception e) { return def; }
    }

    /** Nombre publico de la version (p. ej. "USBTV 1.0 Alpha — Edición de laboratorio"), definido en la imagen. */
    static String publicName() {
        String n = prop("ro.usbtv.name", "");
        return n.length() > 0 ? n : "USBTV OS " + versionLabel();
    }
    /** Nombre corto para la cabecera: "USBTV 1.0 Alpha" (sin la edicion). */
    static String shortName() { String n = publicName(); int i = n.indexOf(" — "); return i > 0 ? n.substring(0, i) : n; }
    static String versionLabel() {
        String ch = prop("ro.usbtv.channel", "alpha");
        return prop("ro.usbtv.version", VERSION) + " " + ch.substring(0, 1).toUpperCase(Locale.ROOT) + ch.substring(1);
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
        l.setAdapter(a); l.setSelector(focusBg()); l.setDivider(new ColorDrawable(Color.TRANSPARENT)); l.setDividerHeight(4);
        l.setItemsCanFocus(false); l.setFocusable(true);
        return l;
    }

    <T> ArrayAdapter<T> adapter(List<T> items, final int size) {
        return new ArrayAdapter<T>(this, android.R.layout.simple_list_item_1, items) {
            @Override public View getView(int p, View v, ViewGroup g) {
                TextView t = (TextView) super.getView(p, v, g);
                t.setTextColor(TXT); t.setTextSize(size); t.setPadding(22, 10, 22, 10); return t;
            }
        };
    }

    void err(String where, Throwable e) { err(where + ": " + e); }
    void err(String msg) {
        String line = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(new Date()) + "  " + msg;
        errors.add(line); while (errors.size() > 50) errors.remove(0);
        android.util.Log.w("USBTV", "error: " + msg);
        try { FileWriter w = new FileWriter(new File(getFilesDir(), "errores.log"), true); w.write(line + "\n"); w.close(); }
        catch (Exception e) { /* sin espacio: queda solo en memoria */ }
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        // El explorador entrega archivos locales (file://) al instalador de paquetes y a otras apps del sistema.
        StrictMode.setVmPolicy(new StrictMode.VmPolicy.Builder().build());
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        audio = (AudioManager) getSystemService(AUDIO_SERVICE);
        prefs = getSharedPreferences("usbtv", MODE_PRIVATE);
        lm = new ListManager(getFilesDir(), prop("persist.usbtv.lists_base", prop("ro.usbtv.lists_base", ListManager.DEFAULT_BASE)), PUBKEYS);
        avisoArranque();
        try { BufferedReader r = new BufferedReader(new FileReader(new File(getFilesDir(), "errores.log"))); String l;
            while ((l = r.readLine()) != null) { errors.add(l); if (errors.size() > 50) errors.remove(0); } r.close(); }
        catch (Exception e) { /* primer arranque */ }

        FrameLayout root = new FrameLayout(this); root.setBackgroundColor(BG);
        LinearLayout col = new LinearLayout(this); col.setOrientation(LinearLayout.VERTICAL); col.setPadding(40, 24, 40, 16);
        LinearLayout top = new LinearLayout(this); top.setGravity(Gravity.CENTER_VERTICAL);
        TextView logo = tv("USBTV", 32, ACCENT); logo.setTypeface(Typeface.DEFAULT_BOLD);
        TextView os = tv("  " + shortName() + "  ·  Android " + Build.VERSION.RELEASE + "  ·  " + System.getProperty("os.arch"), 15, DIM);
        clock = tv("", 20, TXT); clock.setGravity(Gravity.RIGHT);
        top.addView(logo); top.addView(os, new LinearLayout.LayoutParams(0, -2, 1)); top.addView(clock);
        col.addView(top);
        status = tv("Cargando listas...", 14, DIM); status.setPadding(0, 4, 0, 12);
        col.addView(status);

        LinearLayout body = new LinearLayout(this);
        List<String> m = new ArrayList<String>(); Collections.addAll(m, MENU);
        menu = list(adapter(m, 19));
        LinearLayout.LayoutParams mp = new LinearLayout.LayoutParams(360, -1); mp.rightMargin = 22;
        GradientDrawable pb = new GradientDrawable(); pb.setColor(PANEL); pb.setCornerRadius(16);
        menu.setBackground(pb); menu.setPadding(10, 10, 10, 10);
        body.addView(menu, mp);
        content = new FrameLayout(this);
        GradientDrawable cb = new GradientDrawable(); cb.setColor(PANEL); cb.setCornerRadius(16);
        content.setBackground(cb); content.setPadding(16, 12, 16, 12);
        body.addView(content, new LinearLayout.LayoutParams(0, -1, 1));
        col.addView(body, new LinearLayout.LayoutParams(-1, 0, 1));
        TextView help = tv("Flechas: moverse   OK: elegir   Atras: volver   CH+/CH-: canal   F: favorito   G: filtro   +/-: volumen", 13, DIM);
        help.setPadding(0, 10, 0, 0);
        col.addView(help);
        root.addView(col);

        channels = list(chAdapter = adapter(shown, 18));
        files = list(filesAdapter = adapter(entryLabels, 18));
        apps = list(appsAdapter = adapter(appLabels, 18));
        settingsList = list(settingsAdapter = adapter(settingRows, 17));
        storageList = list(storageAdapter = adapter(storageRows, 17));
        info = tv("", 17, TXT); info.setLineSpacing(4, 1.1f);
        header = tv("", 15, ACCENT); header.setPadding(8, 0, 8, 8);

        video = new VideoView(this); video.setVisibility(View.GONE);  // sin fondo: un fondo opaco tapa la Surface del video
        root.addView(video, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        // Composicion por software cuando el sistema no tiene GPU (EGL ANGLE/SwiftShader no muestra YV12).
        String vr = prop("persist.usbtv.video_render", "auto");
        softRender = vr.equals("soft") || (vr.equals("auto") && prop("ro.hardware.egl", "").equals("angle"));
        soft = new SoftVideoView(this); soft.setVisibility(View.GONE);
        for (int i = 0; i < prefs.getInt("aspect", 0); i++) soft.cycleAspect();
        root.addView(soft, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        soft.setListener(new SoftVideoView.Listener() {
            public void onPrepared(final int w, final int h) { ui.post(new Runnable() { public void run() { prepared(w, h); } }); }
            public void onError(final int what, final int extra) { ui.post(new Runnable() { public void run() { playError(what, extra); } }); }
            public void onFrame(long n) { if (n == 1 || n % 100 == 0) android.util.Log.i("USBTV", "cuadros mostrados: " + n); }
            public void onCompletion() { ui.post(new Runnable() { public void run() { completed(); } }); }
        });
        image = new ImageView(this); image.setBackgroundColor(Color.BLACK); image.setScaleType(ImageView.ScaleType.FIT_CENTER); image.setVisibility(View.GONE);
        root.addView(image, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        subs = tv("", 26, Color.WHITE); subs.setGravity(Gravity.CENTER); subs.setShadowLayer(4, 2, 2, Color.BLACK); subs.setVisibility(View.GONE);
        FrameLayout.LayoutParams sp = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM); sp.bottomMargin = 50; sp.leftMargin = 80; sp.rightMargin = 80;
        root.addView(subs, sp);
        osd = tv("", 22, Color.WHITE); osd.setBackgroundColor(0xAA000000); osd.setPadding(28, 14, 28, 14); osd.setVisibility(View.GONE);
        FrameLayout.LayoutParams op = new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.LEFT); op.leftMargin = 40; op.topMargin = 30;
        root.addView(osd, op);
        banner = tv("", 17, Color.BLACK); banner.setBackgroundColor(WARN); banner.setPadding(24, 10, 24, 10); banner.setVisibility(View.GONE);
        FrameLayout.LayoutParams bp = new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.RIGHT); bp.rightMargin = 40; bp.topMargin = 70;
        root.addView(banner, bp);
        setContentView(root);

        video.setOnErrorListener(new MediaPlayer.OnErrorListener() {
            public boolean onError(MediaPlayer p, int what, int extra) { playError(what, extra); return true; }
        });
        video.setOnPreparedListener(new MediaPlayer.OnPreparedListener() {
            public void onPrepared(MediaPlayer p) { prepared(p.getVideoWidth(), p.getVideoHeight()); }
        });
        video.setOnCompletionListener(new MediaPlayer.OnCompletionListener() {
            public void onCompletion(MediaPlayer p) { completed(); }
        });
        menu.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> p, View v, int i, long id) { show(i); }
            public void onNothingSelected(AdapterView<?> p) {}
        });
        menu.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { show(i); focusContent(); }
        });
        channels.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { retries = 0; playChannel(i); }
        });
        files.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { openEntry(i); }
        });
        apps.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { launchApp(i); }
        });
        settingsList.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { settingAction(i, 0); }
        });
        storageList.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            public void onItemClick(AdapterView<?> p, View v, int i, long id) { storageAction(i); }
        });
        menu.requestFocus(); menu.setSelection(0); show(0);
        // salir del "modo tactil" para que la primera tecla del control remoto ya mueva el foco
        ui.post(new Runnable() { public void run() { menu.requestFocusFromTouch(); menu.setSelection(0); } });
        tick(); refresh(); progress();
    }

    // ------------------------------------------------------------------ reloj, red y avisos
    void tick() {
        Date d = new Date();
        String n = net();
        clock.setText((n.startsWith("sin") ? "Sin red" : "En linea") + "   " + new SimpleDateFormat("EEE d MMM", new Locale("es", "CL")).format(d) + "  " + new SimpleDateFormat("HH:mm", Locale.ROOT).format(d));
        if (lastNet != null && !lastNet.equals(n)) notifyUser(n.startsWith("sin") ? "Se perdio la conexion de red" : "Red conectada: " + n);
        lastNet = n;
        if (last != null) status.setText("Listas: " + last.indexState + "  ·  " + all.size() + " canales  ·  red: " + n);
        ui.postDelayed(new Runnable() { public void run() { tick(); } }, 10000);
    }

    void notifyUser(String msg) {
        banner.setText(msg); banner.setVisibility(View.VISIBLE); banner.bringToFront();
        android.util.Log.i("USBTV", "aviso: " + msg);
        ui.removeCallbacks(hideBanner); ui.postDelayed(hideBanner, 5000);
    }
    final Runnable hideBanner = new Runnable() { public void run() { banner.setVisibility(View.GONE); } };

    void refresh() {
        new Thread(new Runnable() { public void run() {
            final ListManager.Result r = lm.refresh();
            ui.post(new Runnable() { public void run() { applyLists(r); } });
        }}).start();
    }
    final Runnable periodic = new Runnable() { public void run() { refresh(); ui.postDelayed(this, 6L * 3600 * 1000); } };
    { ui.postDelayed(periodic, 6L * 3600 * 1000); } // actualizacion automatica cada 6 horas

    void applyLists(ListManager.Result r) {
        boolean first = last == null;
        last = r; all.clear();
        for (List<M3U.Channel> l : r.channels.values()) all.addAll(l);
        Set<String> fav = favs();
        for (M3U.Channel c : all) c.favorite = fav.contains(c.url);
        buildFilters(); applyFilter();
        status.setText("Listas: " + r.indexState + "  ·  " + all.size() + " canales  ·  red: " + net());
        android.util.Log.i("USBTV", "listas: " + r.indexState + " canales=" + all.size());
        if (!first) notifyUser("Listas actualizadas: " + all.size() + " canales");
        if (section == S_TV || section == S_LISTS) show(section);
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

    static String tail(String p, int n) {
        String[] l = file(p).split("\n"); StringBuilder s = new StringBuilder();
        for (int i = Math.max(0, l.length - n); i < l.length; i++) s.append(l[i]).append('\n');
        return s.toString().trim();
    }

    String ips() {
        StringBuilder s = new StringBuilder();
        try { for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces()))
            for (InetAddress a : Collections.list(n.getInetAddresses()))
                if (!a.isLoopbackAddress() && a.getAddress().length == 4) s.append(n.getName()).append(' ').append(a.getHostAddress()).append("  ");
        } catch (Exception e) { /* sin interfaces */ }
        return s.length() == 0 ? "ninguna" : s.toString();
    }

    static String size(long b) {
        if (b < 1024) return b + " B";
        if (b < 1 << 20) return String.format(Locale.ROOT, "%.1f KB", b / 1024.0);
        if (b < 1L << 30) return String.format(Locale.ROOT, "%.1f MB", b / 1048576.0);
        return String.format(Locale.ROOT, "%.2f GB", b / 1073741824.0);
    }

    static String time(int ms) { int s = Math.max(0, ms / 1000); return String.format(Locale.ROOT, "%d:%02d", s / 60, s % 60); }

    // ------------------------------------------------------------------ secciones
    void focusContent() {
        View v = content.getChildCount() == 0 ? null : content.getChildAt(0);
        if (v instanceof LinearLayout && ((LinearLayout) v).getChildCount() > 1) v = ((LinearLayout) v).getChildAt(1);
        if (v instanceof ListView && ((ListView) v).getCount() > 0) { v.requestFocus(); if (((ListView) v).getSelectedItemPosition() < 0) ((ListView) v).setSelection(0); }
        else if (v instanceof ScrollView) v.requestFocus();
    }

    View withHeader(String h, View list) {
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL);
        header.setText(h); if (header.getParent() != null) ((ViewGroup) header.getParent()).removeView(header);
        if (list.getParent() != null) ((ViewGroup) list.getParent()).removeView(list);
        l.addView(header); l.addView(list, new LinearLayout.LayoutParams(-1, 0, 1));
        return l;
    }

    void text(String s) {
        ScrollView sv = new ScrollView(this); sv.setFocusable(true); info.setText(s);
        if (info.getParent() != null) ((ViewGroup) info.getParent()).removeView(info);
        sv.addView(info); content.addView(sv);
    }

    void show(int i) {
        if (i != section || content.getChildCount() == 0) android.util.Log.i("USBTV", "seccion: " + MENU[i]);
        section = i;
        content.removeAllViews();
        StringBuilder s = new StringBuilder();
        switch (i) {
        case S_TV:
            if (all.isEmpty()) { text("No hay canales.\n\nLas listas oficiales de usbtv.win solo publican canales verificados y con autorizacion documentada. Si no hay ninguno, la lista queda vacia."); return; }
            content.addView(withHeader(tvHeader(), channels)); return;
        case S_MEDIA:
            listDir(cwd); android.util.Log.i("USBTV", "carpeta: " + (cwd == null ? "(ubicaciones)" : cwd.getPath()));
            content.addView(withHeader(cwd == null ? "Multimedia: elija una ubicacion" : cwd.getPath(), files)); return;
        case S_APPS:
            loadApps(); content.addView(withHeader("OK: abrir   U o MENU: desinstalar (solo apps instaladas por el usuario)", apps)); return;
        case S_SETTINGS:
            buildSettings(); content.addView(withHeader("Configuracion del sistema", settingsList)); return;
        case S_STORAGE:
            buildStorage(); content.addView(withHeader("Almacenamiento", storageList)); return;
        case S_LISTS:
            s.append("Origen: ").append(lm.base()).append("\n\n");
            if (last == null) s.append("Actualizando...");
            else { s.append("Indice: ").append(last.indexState).append(" (serial ").append(last.serial).append(")\n\n");
                for (String k : last.state.keySet()) s.append(k).append(".m3u: ").append(last.state.get(k)).append("  ·  ").append(last.channels.get(k).size()).append(" canales\n");
                s.append("\nActualizacion automatica cada 6 horas. Firma Ed25519 + SHA-256 por lista; si algo falla se usa la ultima lista valida guardada."); }
            break;
        case S_DEVICE: { String di = deviceInfo(); s.append(di); android.util.Log.i("USBTV", "info dispositivo: " + di.replace('\n', '|')); break; }
        case S_DIAG: s.append(diagnostics()); runNetCheck(); break;
        case S_UPDATES:
            s.append("Version instalada: ").append(publicName()).append("\nIdentificador: ").append(prop("ro.usbtv.release", versionLabel())).append("  (build ").append(prop("ro.usbtv.build", "?")).append(")\n");
            android.util.Log.i("USBTV", "version mostrada: " + publicName() + " | " + prop("ro.usbtv.release", "?") + " | canal " + prop("ro.usbtv.channel", "?"));
            s.append("Canal de distribucion: ").append(prop("ro.usbtv.channel", "alpha")).append("\n\n");
            s.append("Las actualizaciones del sistema llegan como imagen firmada (manifiesto + SHA-256 + Ed25519).\n");
            s.append("Se escriben en la ranura inactiva del pendrive; si el nuevo sistema no arranca 3 veces, se vuelve solo a la version anterior.\n\n");
            s.append("Registro:\n").append(file("/usbtv/boot/update.log"));
            break;
        default:
            s.append(publicName()).append(" (").append(prop("ro.usbtv.release", versionLabel())).append(") - Android personalizado para TV.\n\n");
            android.util.Log.i("USBTV", "acerca de: " + publicName() + " | Android " + Build.VERSION.RELEASE);
            s.append("Base: AOSP 12 (binarios del proyecto redroid, Apache-2.0) + kernel Linux ").append(System.getProperty("os.version")).append(".\n");
            s.append("Estado: Alpha, edicion de laboratorio. Probada solo en emulacion (QEMU, PC x86_64). Ningun televisor real verificado.\n");
            s.append("Versiones 0.1.0 a 0.4.1: antecedentes experimentales y de investigacion.\n");
            s.append("Listas: solo ").append(ListManager.DEFAULT_BASE).append(" (en laboratorio puede apuntar a un servidor local).\n");
            s.append("Contenido de prueba en ").append(MEDIA_ROOT).append(": generado por el proyecto (laboratorio).\n\nhttps://usbtv.win");
        }
        text(s.toString());
    }

    // ------------------------------------------------------------------ TV en vivo: filtros, busqueda, favoritos, historial
    Set<String> favs() { return new LinkedHashSet<String>(prefs.getStringSet("fav", new HashSet<String>())); }

    List<String[]> history() {
        List<String[]> h = new ArrayList<String[]>();
        try { JSONArray a = new JSONArray(prefs.getString("hist", "[]"));
            for (int i = 0; i < a.length(); i++) { JSONObject o = a.getJSONObject(i); h.add(new String[]{o.getString("n"), o.getString("u"), o.optString("t")}); } }
        catch (Exception e) { /* historial vacio */ }
        return h;
    }

    void addHistory(String name, String url) {
        try { JSONArray a = new JSONArray(prefs.getString("hist", "[]")), out = new JSONArray();
            JSONObject o = new JSONObject(); o.put("n", name); o.put("u", url); o.put("t", new SimpleDateFormat("dd-MM HH:mm", Locale.ROOT).format(new Date()));
            out.put(o);
            for (int i = 0; i < a.length() && out.length() < 30; i++) if (!a.getJSONObject(i).getString("u").equals(url)) out.put(a.getJSONObject(i));
            prefs.edit().putString("hist", out.toString()).apply();
        } catch (Exception e) { err("historial", e); }
    }

    void buildFilters() {
        String cur = filters.isEmpty() ? "Todos" : filters.get(filter);
        filters.clear(); filters.add("Todos"); filters.add("Favoritos"); filters.add("Recientes");
        Set<String> lists = new LinkedHashSet<String>(), groups = new LinkedHashSet<String>(), countries = new LinkedHashSet<String>();
        for (M3U.Channel c : all) { lists.add(c.list); if (c.group != null && c.group.length() > 0) groups.add(c.group); if (c.country != null && c.country.length() > 0) countries.add(c.country); }
        for (String l : lists) filters.add("Lista: " + l);
        for (String c : countries) filters.add("Pais: " + c);
        for (String g : groups) filters.add("Categoria: " + g);
        filter = Math.max(0, filters.indexOf(cur));
    }

    void applyFilter() {
        shown.clear();
        String f = filters.isEmpty() ? "Todos" : filters.get(filter);
        List<String> recent = new ArrayList<String>(); for (String[] h : history()) recent.add(h[1]);
        for (M3U.Channel c : all) {
            boolean ok = f.equals("Todos") || (f.equals("Favoritos") && c.favorite) || (f.equals("Recientes") && recent.contains(c.url))
                    || f.equals("Lista: " + c.list) || f.equals("Pais: " + c.country) || f.equals("Categoria: " + c.group);
            if (ok && query.length() > 0 && !c.name.toLowerCase(Locale.ROOT).contains(query.toLowerCase(Locale.ROOT))) ok = false;
            if (ok) shown.add(c);
        }
        if (f.equals("Recientes")) Collections.sort(shown, new Comparator<M3U.Channel>() {
            public int compare(M3U.Channel a, M3U.Channel b) {
                List<String> r = new ArrayList<String>(); for (String[] h : history()) r.add(h[1]);
                return r.indexOf(a.url) - r.indexOf(b.url);
            }
        });
        chAdapter.notifyDataSetChanged();
        header.setText(tvHeader());
        android.util.Log.i("USBTV", "filtro: " + f + " busqueda: '" + query + "' canales=" + shown.size());
    }

    String tvHeader() {
        return "Filtro (G): " + (filters.isEmpty() ? "Todos" : filters.get(filter)) + "   ·   Buscar (escriba): " + (query.length() == 0 ? "-" : query)
                + "   ·   " + shown.size() + " de " + all.size();
    }

    void toggleFavorite() {
        int i = channels.getSelectedItemPosition(); if (i < 0 || i >= shown.size()) return;
        M3U.Channel c = shown.get(i); Set<String> f = favs();
        if (c.favorite) f.remove(c.url); else f.add(c.url);
        c.favorite = !c.favorite; prefs.edit().putStringSet("fav", f).apply();
        notifyUser((c.favorite ? "Agregado a favoritos: " : "Quitado de favoritos: ") + c.name);
        chAdapter.notifyDataSetChanged();
    }

    // ------------------------------------------------------------------ reproduccion
    void playChannel(int i) {
        if (shown.isEmpty()) return;
        i = (i + shown.size()) % shown.size(); playing = i; mode = 1; srt = null;
        playingCh = shown.get(i);
        startPlayer(Uri.parse(playingCh.url));
        osd(playingCh.name + "  (" + playingCh.list + ")  cargando...");
        lastEvent = "abriendo " + playingCh.name;
    }

    void startPlayer(Uri u) {
        image.setVisibility(View.GONE);
        View v = softRender ? soft : video;
        v.setVisibility(View.VISIBLE); v.bringToFront(); subs.bringToFront(); osd.bringToFront();
        if (softRender) { soft.play(this, u); soft.requestFocus(); }
        else { video.setVideoURI(u); video.start(); video.requestFocus(); }
    }

    void prepared(int w, int h) {
        retries = 0;
        if (mode == 1 && playingCh != null) {
            lastEvent = "reproduciendo " + playingCh.name + " " + w + "x" + h + (softRender ? " (composicion por software)" : "");
            addHistory(playingCh.name, playingCh.url); osd(lastEvent); hideOsdLater();
        } else if (mode == 2 && plIndex >= 0) {
            File f = playlist.get(plIndex);
            lastEvent = "reproduciendo archivo " + f.getName() + (w > 0 ? " " + w + "x" + h : " (audio)");
            if (w <= 0) soft.setVisibility(View.VISIBLE);
            osd((w > 0 ? "Video: " : "Audio: ") + f.getName() + "  (" + (plIndex + 1) + "/" + playlist.size() + ")" + (srt != null ? "  ·  subtitulos: " + srt.file : ""));
            hideOsdLater();
        }
        android.util.Log.i("USBTV", lastEvent);
    }

    void completed() {
        if (mode == 2 && plIndex + 1 < playlist.size()) playFile(plIndex + 1);
        else if (mode == 2) { ev("fin de la lista de reproduccion"); stop(); }
    }

    void playError(int what, int extra) {
        android.util.Log.w("USBTV", "error de reproduccion " + what + "/" + extra);
        if (mode == 1 && playingCh != null && retries < 2) {
            retries++; osd("Sin senal de " + playingCh.name + ": reconectando (" + retries + "/2)...");
            err("canal " + playingCh.name + " error " + what + "/" + extra + ", reintento " + retries);
            final int p = playing;
            ui.postDelayed(new Runnable() { public void run() { if (mode == 1 && playing == p) { M3U.Channel c = playingCh; startPlayer(Uri.parse(c.url)); } } }, 3000);
            return;
        }
        if (mode == 1 && playingCh != null) { playingCh.unavailable = true; chAdapter.notifyDataSetChanged(); }
        String what2 = mode == 2 && plIndex >= 0 ? "Archivo no reproducible: " + playlist.get(plIndex).getName() : "Canal no disponible";
        osd(what2 + " (error " + what + "/" + extra + ")"); lastEvent = "error de reproduccion " + what + "/" + extra;
        err(what2 + " error " + what + "/" + extra);
        ui.postDelayed(new Runnable() { public void run() { stop(); } }, 2500);
    }

    void osd(String s) { osd.setText(s); osd.setVisibility(View.VISIBLE); osd.bringToFront(); ui.removeCallbacks(hideOsd); }
    final Runnable hideOsd = new Runnable() { public void run() { if (mode != 0) osd.setVisibility(View.GONE); } };
    void hideOsdLater() { ui.removeCallbacks(hideOsd); ui.postDelayed(hideOsd, 5000); }

    void progress() {
        long now = android.os.SystemClock.uptimeMillis();
        if (mode == 2 && plIndex >= 0 && pDur() > 0 && now - lastPosLog >= 5000) { lastPosLog = now; android.util.Log.i("USBTV", "posicion " + playlist.get(plIndex).getName() + " " + time(pPos()) + " / " + time(pDur())); }
        if (mode == 2 && srt != null && subsOn) {
            String t = srt.at(pPos());
            if (!t.equals(String.valueOf(subs.getText()))) android.util.Log.i("USBTV", "subtitulo: '" + t.replace('\n', ' ') + "' en " + time(pPos()));
            subs.setText(t); subs.setVisibility(t.length() > 0 ? View.VISIBLE : View.GONE); subs.bringToFront();
        } else subs.setVisibility(View.GONE);
        ui.postDelayed(new Runnable() { public void run() { progress(); } }, 250);
    }

    long lastPosLog; // registro de posicion cada 5 s de reloj (el temporizador de 250 ms se atrasa con la CPU ocupada)
    boolean pPlaying() { return softRender ? soft.isPlaying() : video.isPlaying(); }
    void pPause() { if (softRender) soft.pause(); else video.pause(); }
    void pResume() { if (softRender) soft.resume(); else video.start(); }
    int pPos() { return softRender ? soft.position() : video.getCurrentPosition(); }
    int pDur() { return softRender ? soft.duration() : video.getDuration(); }
    void pSeek(int ms) { if (softRender) soft.seek(ms); else video.seekTo(Math.max(0, ms)); }

    void stop() {
        if (mode == 0) return;
        if (softRender) { soft.stop(); soft.setVisibility(View.GONE); } else { video.stopPlayback(); video.setVisibility(View.GONE); }
        image.setImageBitmap(null); image.setVisibility(View.GONE);
        osd.setVisibility(View.GONE); subs.setVisibility(View.GONE);
        int m = mode; mode = 0; srt = null;
        if (m == 1) { channels.requestFocus(); channels.setSelection(playing); playing = -1; }
        else { files.requestFocus(); int k = plIndex >= 0 ? entries.indexOf(playlist.get(plIndex)) : -1; if (k >= 0) files.setSelection(k); plIndex = -1; }
    }

    void audioTrack() {
        if (!softRender) { osd("Seleccion de pista no disponible en modo de video por superficie"); hideOsdLater(); return; }
        List<String> names = new ArrayList<String>(); List<int[]> t = soft.audioTracks(names);
        if (t.size() < 2) { osd("Pistas de audio: " + t.size() + " (nada que cambiar)"); hideOsdLater(); return; }
        int sel = soft.selectedAudio(), k = 0;
        for (int i = 0; i < t.size(); i++) if (t.get(i)[0] == sel) k = i;
        k = (k + 1) % t.size();
        boolean ok = soft.selectTrack(t.get(k)[0]);
        osd("Pista de audio " + (k + 1) + "/" + t.size() + " (" + names.get(k) + ")" + (ok ? "" : ": no se pudo cambiar")); hideOsdLater();
        lastEvent = "pista de audio " + (k + 1) + " " + names.get(k) + (ok ? " seleccionada" : " fallo");
        android.util.Log.i("USBTV", lastEvent);
    }

    void volume(int dir) {
        audio.adjustStreamVolume(AudioManager.STREAM_MUSIC, dir > 0 ? AudioManager.ADJUST_RAISE : AudioManager.ADJUST_LOWER, 0);
        String v = "Volumen " + volPct() + " %"; android.util.Log.i("USBTV", v);
        if (mode != 0) { osd(v); hideOsdLater(); } else notifyUser(v);
        if (section == S_SETTINGS && mode == 0) { buildSettings(); }
    }
    int volPct() { int max = audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC); return max == 0 ? 0 : audio.getStreamVolume(AudioManager.STREAM_MUSIC) * 100 / max; }

    // ------------------------------------------------------------------ explorador de archivos
    static String ext(File f) { String n = f.getName(); int d = n.lastIndexOf('.'); return d < 0 ? "" : n.substring(d + 1).toLowerCase(Locale.ROOT); }
    static int kind(File f) { String e = ext(f); return VIDEO_EXT.contains(e) ? 1 : AUDIO_EXT.contains(e) ? 2 : IMAGE_EXT.contains(e) ? 3 : e.equals("apk") ? 4 : e.equals("m3u") || e.equals("m3u8") ? 5 : 0; }

    List<File> roots() {
        List<File> r = new ArrayList<File>();
        r.add(new File(MEDIA_ROOT)); r.add(new File("/sdcard"));
        File[] st = new File("/storage").listFiles();
        if (st != null) for (File f : st) if (!f.getName().equals("self") && !f.getName().equals("emulated")) r.add(f);
        File[] mr = new File("/mnt/media_rw").listFiles();
        if (mr != null) for (File f : mr) r.add(f);
        return r;
    }

    void listDir(File dir) {
        entries.clear(); entryLabels.clear();
        if (dir == null) {
            for (File f : roots()) {
                entries.add(f);
                String label = f.getPath().equals(MEDIA_ROOT) ? "Pendrive USBTV  (" + MEDIA_ROOT + ")" : f.getPath().equals("/sdcard") ? "Almacenamiento interno  (/sdcard)" : "Unidad USB  (" + f.getPath() + ")";
                entryLabels.add("[ ] " + label + (f.canRead() ? "" : "  - sin acceso"));
            }
        } else {
            entries.add(dir.getParentFile() == null || isRoot(dir) ? null : dir.getParentFile()); entryLabels.add(".. (subir)");
            File[] fs = dir.listFiles();
            if (fs == null) { entryLabels.set(0, ".. (subir)   -   no se puede leer esta carpeta"); err("explorador: no se puede leer " + dir); }
            else {
                Arrays.sort(fs, new Comparator<File>() { public int compare(File a, File b) {
                    if (a.isDirectory() != b.isDirectory()) return a.isDirectory() ? -1 : 1; return a.getName().compareToIgnoreCase(b.getName()); } });
                for (File f : fs) {
                    if (f.getName().startsWith(".")) continue;
                    entries.add(f);
                    String[] tag = {ext(f).equals("srt") ? "[Subtitulos]" : "[Archivo]", "[Video]", "[Audio]", "[Imagen]", "[App]", "[Lista]"};
                    entryLabels.add(f.isDirectory() ? "[Carpeta] " + f.getName() : tag[kind(f)] + " " + f.getName() + "   " + size(f.length()));
                }
            }
        }
        filesAdapter.notifyDataSetChanged();
    }

    boolean isRoot(File d) { for (File r : roots()) if (r.getPath().equals(d.getPath())) return true; return false; }

    void openEntry(int i) {
        if (i < 0 || i >= entries.size()) return;
        File f = entries.get(i);
        android.util.Log.i("USBTV", "abrir: " + (i == 0 && cwd != null ? ".. (" + f + ")" : String.valueOf(f)));
        if (i == 0 && cwd != null) { cwd = f; show(S_MEDIA); files.requestFocus(); files.setSelection(0); return; }
        if (f == null) return;
        if (f.isDirectory()) { cwd = f; show(S_MEDIA); files.requestFocus(); files.setSelection(0); return; }
        int k = kind(f);
        if (k == 1 || k == 2) {
            playlist.clear();
            for (File e : entries) if (e != null && !e.isDirectory() && kind(e) == k) playlist.add(e);
            playFile(playlist.indexOf(f));
        } else if (k == 3) {
            playlist.clear();
            for (File e : entries) if (e != null && !e.isDirectory() && kind(e) == 3) playlist.add(e);
            showImage(playlist.indexOf(f));
        } else if (k == 4) {
            try {
                Intent in = new Intent(Intent.ACTION_VIEW); in.setDataAndType(FilesProvider.uri(f), "application/vnd.android.package-archive");
                in.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION); startActivity(in);
                lastEvent = "instalador abierto para " + f.getName(); android.util.Log.i("USBTV", lastEvent);
            } catch (Exception e) { err("instalar " + f.getName(), e); notifyUser("No se pudo abrir el instalador: " + e.getMessage()); }
        } else if (k == 5) {
            try {
                java.io.FileInputStream in = new java.io.FileInputStream(f); byte[] d = new byte[(int) Math.min(f.length(), 4 << 20)];
                int n = in.read(d); in.close(); List<M3U.Channel> l = M3U.parse(new String(d, 0, Math.max(0, n), "UTF-8"), "local");
                if (l.isEmpty()) { notifyUser("La lista no tiene canales validos"); return; }
                shown.clear(); shown.addAll(l); chAdapter.notifyDataSetChanged(); retries = 0; playChannel(0);
            } catch (Exception e) { err("lista local " + f.getName(), e); }
        } else notifyUser("Tipo de archivo no soportado: " + f.getName());
    }

    void playFile(int i) {
        if (i < 0 || i >= playlist.size()) return;
        plIndex = i; mode = 2; File f = playlist.get(i);
        srt = kind(f) == 1 ? Srt.find(f) : null;
        osd("Abriendo " + f.getName() + "...");
        startPlayer(Uri.fromFile(f));
    }

    void showImage(int i) {
        if (i < 0 || i >= playlist.size()) return;
        plIndex = i; mode = 3; File f = playlist.get(i);
        try {
            BitmapFactory.Options o = new BitmapFactory.Options(); o.inJustDecodeBounds = true; BitmapFactory.decodeFile(f.getPath(), o);
            int ss = 1; while (o.outWidth / ss > 1920 || o.outHeight / ss > 1080) ss *= 2;
            BitmapFactory.Options o2 = new BitmapFactory.Options(); o2.inSampleSize = ss;
            Bitmap bm = BitmapFactory.decodeFile(f.getPath(), o2);
            if (bm == null) throw new Exception("formato no reconocido");
            image.setImageBitmap(bm); image.setVisibility(View.VISIBLE); image.bringToFront(); image.setFocusable(true); image.requestFocus();
            osd("Imagen: " + f.getName() + "  " + o.outWidth + "x" + o.outHeight + "  (" + (i + 1) + "/" + playlist.size() + ")   Izq/Der: anterior/siguiente");
            hideOsdLater();
            lastEvent = "imagen " + f.getName() + " " + o.outWidth + "x" + o.outHeight; android.util.Log.i("USBTV", lastEvent);
        } catch (Exception e) { err("imagen " + f.getName(), e); notifyUser("No se pudo abrir la imagen: " + e.getMessage()); mode = 0; }
    }

    // ------------------------------------------------------------------ aplicaciones
    void loadApps() {
        appInfos.clear(); appLabels.clear();
        PackageManager pm = getPackageManager(); Set<String> seen = new HashSet<String>();
        for (String cat : new String[]{Intent.CATEGORY_LAUNCHER, "android.intent.category.LEANBACK_LAUNCHER"}) {
            Intent q = new Intent(Intent.ACTION_MAIN); q.addCategory(cat);
            for (ResolveInfo r : pm.queryIntentActivities(q, 0)) {
                String p = r.activityInfo.packageName;
                if (p.equals(getPackageName()) || !seen.add(p)) continue;
                appInfos.add(r);
            }
        }
        Collections.sort(appInfos, new Comparator<ResolveInfo>() { public int compare(ResolveInfo a, ResolveInfo b) {
            return String.valueOf(a.loadLabel(getPackageManager())).compareToIgnoreCase(String.valueOf(b.loadLabel(getPackageManager()))); } });
        for (ResolveInfo r : appInfos) {
            boolean sys = (r.activityInfo.applicationInfo.flags & ApplicationInfo.FLAG_SYSTEM) != 0;
            appLabels.add(r.loadLabel(pm) + "   " + (sys ? "(sistema)" : "(instalada)") + "   " + r.activityInfo.packageName);
        }
        if (appInfos.isEmpty()) appLabels.add("No hay aplicaciones con pantalla de inicio.");
        appsAdapter.notifyDataSetChanged();
    }

    void launchApp(int i) {
        if (i < 0 || i >= appInfos.size()) return;
        ResolveInfo r = appInfos.get(i);
        try { Intent in = new Intent(Intent.ACTION_MAIN); in.setClassName(r.activityInfo.packageName, r.activityInfo.name);
            in.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(in); ev("app abierta: " + r.activityInfo.packageName); }
        catch (Exception e) { err("abrir app " + r.activityInfo.packageName, e); notifyUser("No se pudo abrir la aplicacion"); }
    }

    void uninstallSelected() {
        int i = apps.getSelectedItemPosition(); if (i < 0 || i >= appInfos.size()) return;
        ResolveInfo r = appInfos.get(i);
        if ((r.activityInfo.applicationInfo.flags & ApplicationInfo.FLAG_SYSTEM) != 0) { notifyUser("Las apps del sistema no se desinstalan"); return; }
        Intent in = new Intent(Intent.ACTION_DELETE, Uri.parse("package:" + r.activityInfo.packageName)); in.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try { startActivity(in); } catch (Exception e) { err("desinstalar", e); }
    }

    // ------------------------------------------------------------------ configuracion
    void buildSettings() {
        int keep = settingsList.getSelectedItemPosition();
        settingRows.clear();
        android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
        settingRows.add("Idioma: " + Locale.getDefault().getDisplayName(Locale.getDefault()) + "   (OK: cambiar)");
        settingRows.add("Fecha y hora: " + new SimpleDateFormat("EEEE d 'de' MMMM yyyy, HH:mm", new Locale("es", "CL")).format(new Date())
                + "   ·   Zona: " + TimeZone.getDefault().getID() + "   (OK: cambiar)");
        settingRows.add("Volumen multimedia: " + volPct() + " %   (Izq/Der: ajustar)");
        settingRows.add("Red: " + net() + "   ·   IP: " + ips() + "   (OK: configurar)");
        settingRows.add("Pantalla: " + dm.widthPixels + "x" + dm.heightPixels + ", " + dm.densityDpi + " dpi   (OK: ajustes de pantalla)");
        settingRows.add("Sonido   (OK: ajustes de sonido)");
        settingRows.add("Relacion de aspecto del video: " + soft.aspectName() + "   (Izq/Der: cambiar)");
        settingRows.add("Composicion de video: " + (softRender ? "por software (sin GPU)" : "por superficie") + "   (persist.usbtv.video_render)");
        settingRows.add("Teclado virtual y entrada   (OK: ajustes)");
        settingRows.add(resetArmed > System.currentTimeMillis() ? "Restablecer preferencias de USBTV: pulse OK otra vez para confirmar" : "Restablecer preferencias de USBTV (favoritos, historial, aspecto)   (OK)");
        settingRows.add("Todos los ajustes de Android   (OK)");
        settingsAdapter.notifyDataSetChanged();
        if (keep >= 0) settingsList.setSelection(keep);
    }

    void openSettings(String action) {
        try { Intent in = new Intent(action); in.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(in); ev("ajustes: " + action); }
        catch (Exception e) { err("ajustes " + action, e); notifyUser("Este ajuste no esta disponible en esta plataforma"); }
    }

    void settingAction(int i, int dir) {
        switch (i) {
        case 0: if (dir == 0) openSettings(Settings.ACTION_LOCALE_SETTINGS); break;
        case 1: if (dir == 0) openSettings(Settings.ACTION_DATE_SETTINGS); break;
        case 2: if (dir != 0) volume(dir); break;
        case 3: if (dir == 0) openSettings(Settings.ACTION_WIRELESS_SETTINGS); break;
        case 4: if (dir == 0) openSettings(Settings.ACTION_DISPLAY_SETTINGS); break;
        case 5: if (dir == 0) openSettings(Settings.ACTION_SOUND_SETTINGS); break;
        case 6: if (dir != 0) { String a = soft.cycleAspect(); int k = Arrays.asList(SoftVideoView.ASPECTS).indexOf(a); prefs.edit().putInt("aspect", k).apply(); } break;
        case 8: if (dir == 0) openSettings(Settings.ACTION_INPUT_METHOD_SETTINGS); break;
        case 9:
            if (dir != 0) break;
            if (resetArmed > System.currentTimeMillis()) {
                prefs.edit().clear().apply(); resetArmed = 0; while (!soft.aspectName().equals(SoftVideoView.ASPECTS[0])) soft.cycleAspect();
                for (M3U.Channel c : all) c.favorite = false; applyFilter(); notifyUser("Preferencias de USBTV restablecidas");
                ev("preferencias restablecidas");
            } else resetArmed = System.currentTimeMillis() + 5000;
            break;
        case 10: if (dir == 0) openSettings(Settings.ACTION_SETTINGS); break;
        default: break;
        }
        buildSettings();
    }

    // ------------------------------------------------------------------ almacenamiento
    static long du(File f) {
        if (f == null || !f.exists()) return 0;
        if (f.isFile()) return f.length();
        long t = 0; File[] fs = f.listFiles(); if (fs != null) for (File c : fs) t += du(c); return t;
    }
    static void rm(File f) { File[] fs = f.listFiles(); if (fs != null) for (File c : fs) { if (c.isDirectory()) rm(c); c.delete(); } }

    String fsRow(String label, String path) {
        try { StatFs s = new StatFs(path); long tot = s.getTotalBytes(), free = s.getAvailableBytes();
            return label + " (" + path + "): " + size(tot - free) + " usados de " + size(tot) + "  ·  libres " + size(free); }
        catch (Exception e) { return label + " (" + path + "): no disponible"; }
    }

    void buildStorage() {
        storageRows.clear();
        storageRows.add(fsRow("Pendrive USBTV, particion USBTV", "/usbtv"));
        storageRows.add(fsRow("Datos de Android", "/data"));
        storageRows.add(fsRow("Almacenamiento interno", "/sdcard"));
        storageRows.add(fsRow("Sistema (solo lectura + capa en RAM)", "/"));
        storageRows.add("Contenido multimedia en el pendrive: " + size(du(new File(MEDIA_ROOT))));
        storageRows.add("Listas en cache: " + size(du(new File(getFilesDir(), "listas"))) + "   (OK: borrar y volver a descargar)");
        storageRows.add("Temporales del launcher: " + size(du(getCacheDir())) + "   (OK: limpiar)");
        storageRows.add("Registro de errores: " + size(new File(getFilesDir(), "errores.log").length()) + "   (OK: vaciar)");
        storageRows.add("Gestion completa de almacenamiento de Android   (OK)");
        storageAdapter.notifyDataSetChanged();
    }

    void storageAction(int i) {
        if (i == 5) { rm(new File(getFilesDir(), "listas")); notifyUser("Cache de listas borrada: se descargan de nuevo"); refresh(); }
        else if (i == 6) { rm(getCacheDir()); notifyUser("Temporales eliminados"); }
        else if (i == 7) { new File(getFilesDir(), "errores.log").delete(); errors.clear(); notifyUser("Registro de errores vaciado"); }
        else if (i == 8) openSettings(Settings.ACTION_INTERNAL_STORAGE_SETTINGS);
        else return;
        ev("almacenamiento: accion " + i);
        int k = storageList.getSelectedItemPosition(); buildStorage(); storageList.setSelection(k);
    }

    // ------------------------------------------------------------------ informacion y diagnostico
    String deviceInfo() {
        StringBuilder s = new StringBuilder();
        ActivityManager am = (ActivityManager) getSystemService(ACTIVITY_SERVICE); ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo(); am.getMemoryInfo(mi);
        String cpu = "?"; for (String l : file("/proc/cpuinfo").split("\n")) if (l.startsWith("model name") || l.startsWith("Hardware") || l.startsWith("Processor")) { cpu = l.substring(l.indexOf(':') + 1).trim(); break; }
        android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
        s.append("USBTV: ").append(publicName()).append("  (").append(prop("ro.usbtv.release", "?")).append(")   build ").append(prop("ro.usbtv.build", "?")).append("\n");
        s.append("Android: ").append(Build.VERSION.RELEASE).append(" (API ").append(Build.VERSION.SDK_INT).append(")   ").append(Build.ID).append("\n");
        s.append("Dispositivo: ").append(Build.MANUFACTURER).append(" ").append(Build.MODEL).append("  (").append(Build.DEVICE).append(", hardware ").append(Build.HARDWARE).append(")\n");
        s.append("Arquitectura: ").append(System.getProperty("os.arch")).append("   ABI: ").append(Arrays.toString(Build.SUPPORTED_ABIS)).append("\n");
        s.append("Procesador: ").append(cpu).append("   ·   ").append(Runtime.getRuntime().availableProcessors()).append(" nucleos\n");
        s.append("Memoria: ").append(size(mi.totalMem)).append(" en total, ").append(size(mi.availMem)).append(" disponibles").append(mi.lowMemory ? "  (MEMORIA BAJA)" : "").append("\n");
        s.append("Kernel: Linux ").append(System.getProperty("os.version")).append("\n");
        s.append("Pantalla: ").append(dm.widthPixels).append("x").append(dm.heightPixels).append(", ").append(dm.densityDpi).append(" dpi\n");
        s.append("Idioma: ").append(Locale.getDefault()).append("   ·   Zona horaria: ").append(TimeZone.getDefault().getID()).append("\n");
        s.append("Red: ").append(net()).append("   ·   IP: ").append(ips()).append("\n");
        s.append("Ranura de arranque: ").append(prop("ro.boot.usbtv_slot", "?")).append("   ·   Encendido hace ").append(android.os.SystemClock.elapsedRealtime() / 60000).append(" min\n");
        s.append("Huella del sistema: ").append(Build.FINGERPRINT);
        return s.toString();
    }

    String diagnostics() {
        StringBuilder s = new StringBuilder();
        ActivityManager am = (ActivityManager) getSystemService(ACTIVITY_SERVICE); ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo(); am.getMemoryInfo(mi);
        s.append("Estado: ").append(errors.isEmpty() ? "sin errores registrados" : errors.size() + " errores registrados (abajo)").append("\n");
        s.append("Ultimo evento: ").append(lastEvent).append("\n");
        s.append("Red: ").append(net()).append("   ·   IP: ").append(ips()).append("\n");
        s.append("Prueba de conexion a ").append(lm.base()).append(": ").append(netCheck).append("\n");
        s.append("Listas: ").append(last == null ? "cargando" : last.indexState).append("\n");
        s.append("Recursos: memoria disponible ").append(size(mi.availMem)).append(" de ").append(size(mi.totalMem)).append("   ·   carga ").append(file("/proc/loadavg")).append("\n");
        s.append("Video: ").append(softRender ? "composicion por software" : "superficie").append("   ·   EGL ").append(prop("ro.hardware.egl", "?")).append("\n");
        s.append("Aviso de arranque a usbtv.win: ").append(avisoEstado).append("\n");
        s.append("Ranura: ").append(prop("ro.boot.usbtv_slot", "?")).append("  (").append(file("/usbtv/boot/slot.env").replace('\n', ' ')).append(")\n");
        s.append("\nRegistro de arranque (ultimas lineas):\n").append(tail("/usbtv/boot/boot.log", 4)).append("\n");
        s.append("\nErrores recientes:\n");
        if (errors.isEmpty()) s.append("(ninguno)\n");
        for (int i = errors.size() - 1; i >= Math.max(0, errors.size() - 12); i--) s.append(errors.get(i)).append('\n');
        return s.toString();
    }

    String avisoEstado = "desactivado (el pendrive no tiene registro con consentimiento)";

    /** Aviso anonimo de arranque: una vez por pendrive, cuando hay internet. Reintenta cada minuto durante 30 min. */
    void avisoArranque() {
        final String id = prop("ro.boot.usbtv_aviso_id", ""), token = prop("ro.boot.usbtv_aviso_token", "");
        if (!AvisoArranque.idValido(id, token)) return;
        if (prefs.getBoolean("aviso_enviado_" + id, false)) { avisoEstado = "enviado (este pendrive ya cuenta)"; return; }
        avisoEstado = "pendiente: se enviara cuando haya internet";
        new Thread(new Runnable() { public void run() {
            java.util.Map<String, Object> s = AvisoArranque.senales("");
            final java.util.List<String> emu = AvisoArranque.motivosEmulacion(s);
            String abi = Build.SUPPORTED_ABIS.length > 0 ? Build.SUPPORTED_ABIS[0] : "";
            String body = AvisoArranque.cuerpo(id, token, prop("ro.usbtv.version", VERSION), System.getProperty("os.arch"), abi, s);
            for (int i = 0; i < 30; i++) {
                int code = AvisoArranque.enviar(body);
                android.util.Log.i("USBTV", "aviso de arranque: HTTP " + code + (emu.isEmpty() ? "" : " (emulacion: " + emu + ")"));
                if (code == 200 || code == 201 || code == 404 || code == 400) {
                    final String st = code == 404 || code == 400 ? "rechazado por el sitio (HTTP " + code + ")"
                            : emu.isEmpty() ? "enviado" : "enviado; el sitio lo registra como emulacion y no lo cuenta como TV";
                    prefs.edit().putBoolean("aviso_enviado_" + id, true).apply();
                    ui.post(new Runnable() { public void run() { avisoEstado = st; } });
                    return;
                }
                try { Thread.sleep(60000); } catch (InterruptedException e) { return; }
            }
        }}).start();
    }

    void runNetCheck() {
        new Thread(new Runnable() { public void run() {
            String r;
            try {
                URL u = new URL(lm.base() + "index.json"); long t0 = System.currentTimeMillis();
                InetAddress a = InetAddress.getByName(u.getHost());
                HttpURLConnection c = (HttpURLConnection) u.openConnection(); c.setConnectTimeout(6000); c.setReadTimeout(6000);
                int code = c.getResponseCode(); c.disconnect();
                r = "DNS " + u.getHost() + " -> " + a.getHostAddress() + ", HTTP " + code + " en " + (System.currentTimeMillis() - t0) + " ms";
            } catch (Exception e) { r = "fallo: " + e.getMessage(); }
            final String res = r; android.util.Log.i("USBTV", "diagnostico red: " + r);
            ui.post(new Runnable() { public void run() { netCheck = res; if (section == S_DIAG && mode == 0) { info.setText(diagnostics()); } } });
        }}).start();
    }

    // ------------------------------------------------------------------ teclado y control remoto
    static boolean isBack(int k) { return k == KeyEvent.KEYCODE_BACK || k == KeyEvent.KEYCODE_ESCAPE || k == KeyEvent.KEYCODE_DEL; }

    @Override
    public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getAction() != KeyEvent.ACTION_DOWN) return super.dispatchKeyEvent(e);
        int k = e.getKeyCode();
        if (k == KeyEvent.KEYCODE_VOLUME_UP || k == KeyEvent.KEYCODE_VOLUME_DOWN || k == KeyEvent.KEYCODE_VOLUME_MUTE) return super.dispatchKeyEvent(e);
        if (k == KeyEvent.KEYCODE_PLUS || k == KeyEvent.KEYCODE_EQUALS || k == KeyEvent.KEYCODE_NUMPAD_ADD) { volume(1); return true; }
        if (k == KeyEvent.KEYCODE_MINUS || k == KeyEvent.KEYCODE_NUMPAD_SUBTRACT) { volume(-1); return true; }
        if (mode == 3) { // visor de imagenes
            if (isBack(k)) { stop(); return true; }
            if (k == KeyEvent.KEYCODE_DPAD_RIGHT || k == KeyEvent.KEYCODE_CHANNEL_UP || k == KeyEvent.KEYCODE_PAGE_UP) { showImage((plIndex + 1) % playlist.size()); return true; }
            if (k == KeyEvent.KEYCODE_DPAD_LEFT || k == KeyEvent.KEYCODE_CHANNEL_DOWN || k == KeyEvent.KEYCODE_PAGE_DOWN) { showImage((plIndex - 1 + playlist.size()) % playlist.size()); return true; }
            return true;
        }
        if (mode == 1 || mode == 2) {
            if (isBack(k)) { stop(); return true; }
            boolean pp = k == KeyEvent.KEYCODE_DPAD_CENTER || k == KeyEvent.KEYCODE_ENTER || k == KeyEvent.KEYCODE_SPACE || k == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE
                    || k == KeyEvent.KEYCODE_MEDIA_PAUSE || k == KeyEvent.KEYCODE_MEDIA_PLAY;
            if (pp) {
                if (pPlaying()) { pPause(); osd("Pausa   " + time(pPos()) + (pDur() > 0 ? " / " + time(pDur()) : "")); lastEvent = "pausa en " + time(pPos()); }
                else { pResume(); osd("Reproduciendo   " + time(pPos())); hideOsdLater(); lastEvent = "reanudado en " + time(pPos()); }
                android.util.Log.i("USBTV", lastEvent);
                return true;
            }
            if (k == KeyEvent.KEYCODE_MEDIA_STOP) { stop(); return true; }
            if (k == KeyEvent.KEYCODE_A || k == KeyEvent.KEYCODE_PROG_RED) { if (softRender) { String a = soft.cycleAspect(); osd("Relacion de aspecto: " + a); hideOsdLater(); lastEvent = "aspecto " + a; android.util.Log.i("USBTV", lastEvent); } return true; }
            if (k == KeyEvent.KEYCODE_T || k == KeyEvent.KEYCODE_PROG_GREEN || k == KeyEvent.KEYCODE_MEDIA_AUDIO_TRACK) { audioTrack(); return true; }
            if (k == KeyEvent.KEYCODE_S || k == KeyEvent.KEYCODE_CAPTIONS) { subsOn = !subsOn; osd("Subtitulos: " + (srt == null ? "no hay" : subsOn ? "si" : "no")); hideOsdLater(); return true; }
            if (k == KeyEvent.KEYCODE_I || k == KeyEvent.KEYCODE_INFO) { osd(lastEvent + "   " + time(pPos()) + (pDur() > 0 ? " / " + time(pDur()) : "")); hideOsdLater(); return true; }
            boolean next = k == KeyEvent.KEYCODE_CHANNEL_UP || k == KeyEvent.KEYCODE_PAGE_UP || k == KeyEvent.KEYCODE_DPAD_UP || k == KeyEvent.KEYCODE_MEDIA_NEXT;
            boolean prev = k == KeyEvent.KEYCODE_CHANNEL_DOWN || k == KeyEvent.KEYCODE_PAGE_DOWN || k == KeyEvent.KEYCODE_DPAD_DOWN || k == KeyEvent.KEYCODE_MEDIA_PREVIOUS;
            if (mode == 1) { if (next) { retries = 0; playChannel(playing + 1); } else if (prev) { retries = 0; playChannel(playing - 1); } return true; }
            if (next) { playFile((plIndex + 1) % playlist.size()); return true; }
            if (prev) { playFile((plIndex - 1 + playlist.size()) % playlist.size()); return true; }
            if (k == KeyEvent.KEYCODE_DPAD_RIGHT || k == KeyEvent.KEYCODE_MEDIA_FAST_FORWARD) { pSeek(pPos() + 10000); osd("+10 s   " + time(pPos() + 10000)); hideOsdLater(); return true; }
            if (k == KeyEvent.KEYCODE_DPAD_LEFT || k == KeyEvent.KEYCODE_MEDIA_REWIND) { pSeek(pPos() - 10000); osd("-10 s   " + time(Math.max(0, pPos() - 10000))); hideOsdLater(); return true; }
            return true;
        }
        // En TV en vivo las letras buscan y G cambia el filtro tambien con el foco en el menu: si un filtro deja la
        // lista vacia, el foco vuelve al menu y el usuario debe poder seguir escribiendo o borrar la busqueda.
        boolean inTv = section == S_TV && !all.isEmpty() && (channels.hasFocus() || menu.hasFocus());
        if (inTv && k == KeyEvent.KEYCODE_DEL && query.length() > 0) { query = query.substring(0, query.length() - 1); applyFilter(); return true; }
        if (isBack(k)) {
            if (inTv && query.length() > 0) { query = ""; applyFilter(); return true; }
            if (section == S_MEDIA && files.hasFocus() && cwd != null) { cwd = isRoot(cwd) ? null : cwd.getParentFile(); show(S_MEDIA); files.requestFocus(); files.setSelection(0); return true; }
            if (!menu.hasFocus()) { menu.requestFocus(); return true; }
            return true;
        }
        if (inTv) {
            if ((k == KeyEvent.KEYCODE_F || k == KeyEvent.KEYCODE_PROG_YELLOW || k == KeyEvent.KEYCODE_BOOKMARK) && channels.hasFocus()) { toggleFavorite(); return true; }
            if (k == KeyEvent.KEYCODE_G || k == KeyEvent.KEYCODE_PROG_BLUE || k == KeyEvent.KEYCODE_MENU) { filter = (filter + 1) % filters.size(); applyFilter(); if (!shown.isEmpty()) channels.setSelection(0); return true; }
            int u = e.getUnicodeChar();
            if (u > 32 && Character.isLetterOrDigit(u) && k != KeyEvent.KEYCODE_F && k != KeyEvent.KEYCODE_G) { query += (char) u; applyFilter(); if (!shown.isEmpty()) channels.setSelection(0); return true; }
            if (k == KeyEvent.KEYCODE_SPACE && query.length() > 0) { query += " "; applyFilter(); return true; }
        }
        if (section == S_APPS && apps.hasFocus() && (k == KeyEvent.KEYCODE_U || k == KeyEvent.KEYCODE_MENU || k == KeyEvent.KEYCODE_PROG_RED)) { uninstallSelected(); return true; }
        if (section == S_SETTINGS && settingsList.hasFocus() && (k == KeyEvent.KEYCODE_DPAD_LEFT || k == KeyEvent.KEYCODE_DPAD_RIGHT)) {
            int i = settingsList.getSelectedItemPosition();
            if (i == 2 || i == 6) { settingAction(i, k == KeyEvent.KEYCODE_DPAD_RIGHT ? 1 : -1); return true; }
            if (k == KeyEvent.KEYCODE_DPAD_LEFT) { menu.requestFocus(); return true; }
        }
        if (k == KeyEvent.KEYCODE_DPAD_RIGHT && menu.hasFocus()) { focusContent(); return true; }
        if (k == KeyEvent.KEYCODE_DPAD_LEFT && !menu.hasFocus()) { menu.requestFocus(); return true; }
        return super.dispatchKeyEvent(e);
    }

    /** HOME pulsado de nuevo: si cambio el servidor de listas (persist.usbtv.lists_base) se usa sin reiniciar la app. */
    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        String base = prop("persist.usbtv.lists_base", prop("ro.usbtv.lists_base", ListManager.DEFAULT_BASE));
        String nb = base.endsWith("/") ? base : base + "/";
        if (!nb.equals(lm.base())) {
            android.util.Log.i("USBTV", "servidor de listas: " + nb);
            lm = new ListManager(getFilesDir(), base, PUBKEYS); refresh();
        }
    }

    @Override protected void onResume() {
        super.onResume();
        if (mode == 0 && (section == S_APPS || section == S_SETTINGS || section == S_STORAGE)) { boolean inContent = !menu.hasFocus(); show(section); if (inContent) focusContent(); }
    }
    @Override protected void onPause() { super.onPause(); if (mode == 1 || mode == 2) pPause(); }
}
