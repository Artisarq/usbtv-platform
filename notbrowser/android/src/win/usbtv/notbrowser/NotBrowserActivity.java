package win.usbtv.notbrowser;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.ComponentCallbacks2;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.database.Cursor;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkInfo;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.os.Debug;
import android.os.Handler;
import android.os.Looper;
import android.provider.DocumentsContract;
import android.provider.OpenableColumns;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.SslErrorHandler;
import android.webkit.URLUtil;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebStorage;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

import win.usbtv.notbrowser.oauth.Redact;

/** NotBrowser (componente 21 de USBTV OS): escritorio web local + superficies de navegación WebView aisladas.
 *  - El escritorio se sirve desde los assets del APK en https://appassets.androidplatform.net/notbrowser/ y es la ÚNICA
 *    página con el puente NotBrowserNative. No puede salir de ese origen.
 *  - Cada ventana de navegador es un WebView nativo SIN puente, sin acceso a archivos, con TLS estricto, colocado sobre
 *    el rectángulo que el escritorio le indica. Así no se usan iframes para navegar (sección 138).
 *  - MI PC usa OAuth oficial de Google (DriveController) y guarda tokens en TokenVault (Android Keystore). */
public class NotBrowserActivity extends Activity {
    static final String TAG = "NotBrowser";
    static final String ORIGIN = "https://appassets.androidplatform.net";
    static final String BASE = ORIGIN + "/notbrowser/";
    static final String ACTION_OPEN = "win.usbtv.notbrowser.OPEN";
    static final int RQ_SAVE = 0x4e00, RQ_PICK = 0x4e01, RQ_OAUTHCFG = 0x4e02;

    final Handler ui = new Handler(Looper.getMainLooper());
    final ExecutorService io = Executors.newCachedThreadPool();
    FrameLayout root, layer;
    WebView desktop;
    volatile boolean desktopReady = false;
    final Map<String, WebView> surfaces = new HashMap<String, WebView>();
    final Map<String, Boolean> privateSurf = new HashMap<String, Boolean>();
    String focusedSurface = null, pendingUrl = null;
    DriveController drive;
    long startMs;

    // ------------------------------------------------------------------ ciclo de vida
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        startMs = android.os.SystemClock.elapsedRealtime();
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        root = new FrameLayout(this); root.setBackgroundColor(0xFF1F201E);
        desktop = new WebView(this);
        WebSettings s = desktop.getSettings();
        s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        s.setAllowFileAccessFromFileURLs(false); s.setAllowUniversalAccessFromFileURLs(false);
        s.setMediaPlaybackRequiresUserGesture(true); s.setSupportMultipleWindows(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        desktop.setBackgroundColor(0xFF1F201E);
        desktop.setWebViewClient(new DesktopClient());
        desktop.setWebChromeClient(new WebChromeClient());
        desktop.addJavascriptInterface(new Bridge(), "NotBrowserNative");
        root.addView(desktop, new FrameLayout.LayoutParams(-1, -1));
        layer = new FrameLayout(this);
        root.addView(layer, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        drive = new DriveController(this);
        pendingUrl = urlFrom(getIntent());
        desktop.loadUrl(BASE + "index.html");
        watchNetwork();
        log("inicio intent=" + (getIntent() == null ? "-" : getIntent().getAction()) + " webview=" + engineVersion());
    }

    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        String u = urlFrom(i);
        if (u != null) { if (desktopReady) js("NB.openBrowser(" + JSONObject.quote(u) + ", false)"); else pendingUrl = u; }
    }

    static String urlFrom(Intent i) {
        if (i == null) return null;
        String u = i.getStringExtra("url");
        if (u == null && i.getData() != null) u = i.getData().toString();
        if (u == null) return null;
        String l = u.toLowerCase();
        return l.startsWith("https://") || l.startsWith("http://") ? u : null;
    }

    @Override protected void onDestroy() {
        for (WebView w : surfaces.values()) { try { w.destroy(); } catch (Exception ignored) {} }
        surfaces.clear(); drive.cancel(); io.shutdownNow();
        desktop.destroy(); super.onDestroy();
    }

    // ------------------------------------------------------------------ escritorio local (assets)
    class DesktopClient extends WebViewClient {
        @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
            if (url != null && url.startsWith(BASE)) return false;
            log("escritorio: navegacion bloqueada fuera del origen local"); return true;
        }
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return serve(r.getUrl().toString()); }
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, String url) { return serve(url); }
        @Override public void onPageStarted(WebView v, String url, android.graphics.Bitmap f) { desktopReady = false; }
        @Override public void onPageFinished(WebView v, String url) {
            desktopReady = url != null && url.startsWith(BASE);
            if (desktopReady) {
                log("escritorio cargado en " + (android.os.SystemClock.elapsedRealtime() - startMs) + " ms");
                if (pendingUrl != null) { js("NB.openBrowser(" + JSONObject.quote(pendingUrl) + ", false)"); pendingUrl = null; }
            }
        }
        @Override public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) { h.cancel(); }
    }

    WebResourceResponse serve(String url) {
        if (url == null || !url.startsWith(BASE)) return new WebResourceResponse("text/plain", "utf-8", 403, "Prohibido", null, new ByteArrayInputStream(new byte[0]));
        String path = Uri.parse(url).getPath();
        if (path == null || path.contains("..")) return null;
        String asset = path.substring(1); // notbrowser/...
        try {
            InputStream in = getAssets().open(asset);
            String ext = asset.substring(asset.lastIndexOf('.') + 1).toLowerCase();
            String mime = "html".equals(ext) ? "text/html" : "js".equals(ext) || "mjs".equals(ext) ? "text/javascript" : "css".equals(ext) ? "text/css"
                    : "json".equals(ext) ? "application/json" : "svg".equals(ext) ? "image/svg+xml" : "wasm".equals(ext) ? "application/wasm" : "application/octet-stream";
            Map<String, String> h = new HashMap<String, String>();
            h.put("Cache-Control", "no-store"); h.put("X-Content-Type-Options", "nosniff");
            return new WebResourceResponse(mime, mime.startsWith("text") || mime.endsWith("json") ? "utf-8" : null, 200, "OK", h, in);
        } catch (Exception e) {
            return new WebResourceResponse("text/plain", "utf-8", 404, "No encontrado", null, new ByteArrayInputStream(new byte[0]));
        }
    }

    void js(final String code) {
        ui.post(new Runnable() { public void run() { if (desktopReady) desktop.evaluateJavascript(code, null); } });
    }

    void emit(JSONObject e) { js("NB.onNative(" + e.toString() + ")"); }

    static JSONObject ev(Object... kv) {
        JSONObject o = new JSONObject();
        try { for (int i = 0; i + 1 < kv.length; i += 2) o.put((String) kv[i], kv[i + 1] == null ? JSONObject.NULL : kv[i + 1]); } catch (Exception ignored) {}
        return o;
    }

    static void log(String m) { Log.i(TAG, Redact.apply(m)); }

    // ------------------------------------------------------------------ superficies de navegación aisladas
    WebView newSurface(final String id, final boolean priv) {
        final WebView w = new WebView(this);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        s.setAllowFileAccessFromFileURLs(false); s.setAllowUniversalAccessFromFileURLs(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setSupportMultipleWindows(false); s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setGeolocationEnabled(false); s.setSaveFormData(false); s.setMediaPlaybackRequiresUserGesture(true);
        s.setUseWideViewPort(true); s.setLoadWithOverviewMode(true); s.setBuiltInZoomControls(false);
        if (priv) s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        try { WebSettings.class.getMethod("setSafeBrowsingEnabled", boolean.class).invoke(s, true); } catch (Exception ignored) {}
        CookieManager.getInstance().setAcceptThirdPartyCookies(w, false);
        w.setBackgroundColor(Color.WHITE);
        w.setFocusable(true); w.setFocusableInTouchMode(true);
        w.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
                String l = url == null ? "" : url.toLowerCase();
                if (l.startsWith("https://") || l.startsWith("http://")) return false;
                log("superficie " + id + ": esquema bloqueado " + Uri.parse(url).getScheme());
                emit(ev("type", "error", "id", id, "url", v.getUrl(), "description", "NotBrowser no abre enlaces " + Uri.parse(url).getScheme() + ":"));
                return true;
            }
            @Override public void onPageStarted(WebView v, String url, android.graphics.Bitmap f) { nav(id, v, true); }
            @Override public void onPageFinished(WebView v, String url) { nav(id, v, false); log("pagina cargada " + id + " " + Uri.parse(url).getHost()); }
            @SuppressWarnings("deprecation")
            @Override public void onReceivedError(WebView v, int code, String desc, String url) {
                emit(ev("type", "error", "id", id, "url", url, "description", desc));
                log("error de carga " + id + ": " + desc);
            }
            @Override public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) {
                h.cancel(); // nunca se omite TLS
                emit(ev("type", "error", "id", id, "url", e.getUrl(), "description", "certificado no válido (código " + e.getPrimaryError() + "); la carga se detuvo"));
                log("tls rechazado " + id + " codigo=" + e.getPrimaryError());
            }
        });
        w.setWebChromeClient(new WebChromeClient() {
            @Override public void onReceivedTitle(WebView v, String t) { nav(id, v, v.getProgress() < 100); }
        });
        w.setDownloadListener(new DownloadListener() {
            public void onDownloadStart(String url, String ua, String cd, String mime, long len) { downloadRequest(id, url, ua, cd, mime, len); }
        });
        return w;
    }

    void nav(String id, WebView v, boolean loading) {
        if (!loading) log("nav " + id + " " + (v.getUrl() == null ? "-" : Uri.parse(v.getUrl()).getHost()) + " atras=" + v.canGoBack() + " adelante=" + v.canGoForward());
        emit(ev("type", "nav", "id", id, "url", v.getUrl(), "title", v.getTitle(), "canBack", v.canGoBack(), "canForward", v.canGoForward(), "loading", loading));
    }

    FrameLayout.LayoutParams params(JSONObject r) {
        double d = r.optDouble("dpr", getResources().getDisplayMetrics().density);
        FrameLayout.LayoutParams p = new FrameLayout.LayoutParams((int) Math.round(r.optInt("w") * d), (int) Math.round(r.optInt("h") * d));
        p.leftMargin = (int) Math.round(r.optInt("x") * d); p.topMargin = (int) Math.round(r.optInt("y") * d);
        return p;
    }

    void closeSurface(String id) {
        WebView w = surfaces.remove(id); Boolean priv = privateSurf.remove(id);
        if (w == null) return;
        layer.removeView(w); w.stopLoading(); w.onPause();
        if (Boolean.TRUE.equals(priv)) { w.clearHistory(); w.clearCache(true); w.clearFormData(); }
        w.destroy();
        if (id.equals(focusedSurface)) { focusedSurface = null; desktop.requestFocus(); }
        if (Boolean.TRUE.equals(priv) && !privateSurf.containsValue(Boolean.TRUE)) clearBrowsing();
        log("superficie cerrada " + id + " (vivas=" + surfaces.size() + ")");
    }

    void clearBrowsing() {
        CookieManager.getInstance().removeAllCookies(null); CookieManager.getInstance().flush();
        WebStorage.getInstance().deleteAllData();
        for (WebView w : surfaces.values()) w.clearCache(true);
        log("datos de navegacion borrados");
    }

    void returnToDesktop(String id) {
        focusedSurface = null; desktop.requestFocus();
        emit(ev("type", "surface-focus", "id", id, "focused", false));
    }

    // ------------------------------------------------------------------ control remoto
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        int k = e.getKeyCode();
        boolean up = e.getAction() == KeyEvent.ACTION_UP;
        WebView fs = focusedSurface == null ? null : surfaces.get(focusedSurface);
        if (k == KeyEvent.KEYCODE_MENU || k == KeyEvent.KEYCODE_PROG_BLUE || k == KeyEvent.KEYCODE_GUIDE) {
            if (up) { if (fs != null) returnToDesktop(focusedSurface); else emit(ev("type", "remote-key", "key", "menu")); }
            return true;
        }
        if (k == KeyEvent.KEYCODE_BACK || k == KeyEvent.KEYCODE_ESCAPE) {
            if (up) {
                if (fs != null) { if (fs.canGoBack()) fs.goBack(); else returnToDesktop(focusedSurface); }
                else emit(ev("type", "remote-key", "key", "back"));
            }
            return true;
        }
        return super.dispatchKeyEvent(e);
    }

    // ------------------------------------------------------------------ memoria y red (RF131, RF132)
    @Override public void onTrimMemory(int level) {
        super.onTrimMemory(level);
        String l = level >= ComponentCallbacks2.TRIM_MEMORY_RUNNING_CRITICAL && level < ComponentCallbacks2.TRIM_MEMORY_UI_HIDDEN || level >= ComponentCallbacks2.TRIM_MEMORY_COMPLETE ? "critico"
                : level >= ComponentCallbacks2.TRIM_MEMORY_RUNNING_MODERATE && level < ComponentCallbacks2.TRIM_MEMORY_UI_HIDDEN ? "moderado" : null;
        log("onTrimMemory " + level);
        if (l != null) emit(ev("type", "memory", "level", l, "pss_mib", pssMib()));
    }

    @Override public void onLowMemory() { super.onLowMemory(); emit(ev("type", "memory", "level", "critico", "pss_mib", pssMib())); }

    double pssMib() {
        try {
            ActivityManager am = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
            Debug.MemoryInfo[] mi = am.getProcessMemoryInfo(new int[]{android.os.Process.myPid()});
            return mi[0].getTotalPss() / 1024.0;
        } catch (Exception e) { return 0; }
    }

    void watchNetwork() {
        final ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        try {
            cm.registerDefaultNetworkCallback(new ConnectivityManager.NetworkCallback() {
                @Override public void onAvailable(Network n) { emit(ev("type", "network", "online", true)); }
                @Override public void onLost(Network n) { emit(ev("type", "network", "online", false)); }
            });
        } catch (Exception e) { log("sin vigilancia de red: " + e); }
    }

    boolean online() {
        ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        NetworkInfo ni = cm.getActiveNetworkInfo();
        return ni != null && ni.isConnected();
    }

    static String engineVersion() {
        try {
            Object pi = WebView.class.getMethod("getCurrentWebViewPackage").invoke(null);
            if (pi != null) { android.content.pm.PackageInfo p = (android.content.pm.PackageInfo) pi; return p.packageName + " " + p.versionName; }
        } catch (Exception ignored) {}
        return "desconocida";
    }

    // ------------------------------------------------------------------ navegador externo (Google prohíbe autenticar en WebView)
    Intent externalBrowser(String url) {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
        i.addCategory(Intent.CATEGORY_BROWSABLE);
        for (ResolveInfo r : getPackageManager().queryIntentActivities(i, PackageManager.MATCH_DEFAULT_ONLY)) {
            String p = r.activityInfo.packageName;
            if (p.equals(getPackageName()) || p.startsWith("com.android.htmlviewer")) continue;
            i.setClassName(p, r.activityInfo.name); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); return i;
        }
        return null;
    }

    boolean openExternal(String url) {
        Intent i = externalBrowser(url);
        if (i == null) {
            emit(ev("type", "external", "url", url, "opened", false, "message",
                    "Este equipo no tiene un navegador externo compatible. Google no permite iniciar sesión dentro de vistas web incrustadas, así que " + url + " debe abrirse en su teléfono o computador."));
            log("sin navegador externo para " + Uri.parse(url).getHost());
            return false;
        }
        startActivity(i); log("abierto en navegador externo " + Uri.parse(url).getHost()); return true;
    }

    // ------------------------------------------------------------------ descargas (RF123, RF124)
    final Map<String, JSONObject> pendingDl = new HashMap<String, JSONObject>();
    final Map<String, AtomicBoolean> dlCancel = new HashMap<String, AtomicBoolean>();
    String savingId; int dlSeq = 0;

    void downloadRequest(String surfaceId, String url, String ua, String cd, String mime, long len) {
        String l = url.toLowerCase();
        if (!l.startsWith("https://") && !l.startsWith("http://")) { emit(ev("type", "error", "id", surfaceId, "url", url, "description", "descarga no soportada (solo http y https)")); return; }
        String id = "d" + (++dlSeq) + "-" + System.currentTimeMillis();
        String name = URLUtil.guessFileName(url, cd, mime);
        pendingDl.put(id, ev("url", url, "ua", ua, "mime", mime, "bytes", len, "name", name));
        emit(ev("type", "download-request", "id", id, "url", url, "name", name, "mime", mime, "bytes", len));
        log("descarga solicitada " + name + " (" + len + " bytes)");
    }

    void downloadAccept(String id, int maxMib) {
        JSONObject d = pendingDl.get(id); if (d == null) return;
        try { d.put("max", (long) maxMib * 1048576L); } catch (Exception ignored) {}
        savingId = id;
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType(d.optString("mime", "application/octet-stream").isEmpty() ? "application/octet-stream" : d.optString("mime"));
        i.putExtra(Intent.EXTRA_TITLE, d.optString("name"));
        try { startActivityForResult(i, RQ_SAVE); }
        catch (Exception e) { pendingDl.remove(id); emit(ev("type", "download", "id", id, "status", "error", "bytes", 0, "name", d.optString("name"), "error", "no hay selector de archivos de Android")); }
    }

    void runDownload(final String id, final Uri dest) {
        final JSONObject d = pendingDl.remove(id); if (d == null) return;
        final AtomicBoolean cancel = new AtomicBoolean(false); dlCancel.put(id, cancel);
        final String name = d.optString("name");
        io.execute(new Runnable() { public void run() {
            long n = 0; String status = "completada", err = null;
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(d.optString("url")).openConnection();
                c.setConnectTimeout(15000); c.setReadTimeout(30000);
                String ck = CookieManager.getInstance().getCookie(d.optString("url"));
                if (ck != null) c.setRequestProperty("Cookie", ck);
                if (d.optString("ua", null) != null) c.setRequestProperty("User-Agent", d.optString("ua"));
                if (c.getResponseCode() != 200) throw new java.io.IOException("HTTP " + c.getResponseCode());
                InputStream in = c.getInputStream(); OutputStream out = getContentResolver().openOutputStream(dest);
                byte[] buf = new byte[65536]; int r; long last = 0, max = d.optLong("max", 512L * 1048576L);
                while ((r = in.read(buf)) > 0) {
                    if (cancel.get()) { status = "cancelada"; break; }
                    n += r; if (n > max) { status = "error"; err = "supera el límite del perfil"; break; }
                    out.write(buf, 0, r);
                    if (n - last > 262144) { last = n; emit(ev("type", "download", "id", id, "status", "descargando", "bytes", n, "name", name)); }
                }
                in.close(); out.close(); c.disconnect();
            } catch (Exception e) { status = "error"; err = e.getClass().getSimpleName() + ": " + e.getMessage(); }
            if (!"completada".equals(status)) {
                try { DocumentsContract.deleteDocument(getContentResolver(), dest); } catch (Exception ignored) {}
                n = 0;
            }
            dlCancel.remove(id);
            emit(ev("type", "download", "id", id, "status", status, "bytes", n, "name", name, "local_ref", "completada".equals(status) ? dest.toString() : null, "error", err));
            log("descarga " + name + " " + status + " " + n + " bytes");
        } });
    }

    void openLocal(String ref) {
        try {
            Uri u = Uri.parse(ref);
            if (!"content".equals(u.getScheme())) return;
            Intent i = new Intent(Intent.ACTION_VIEW); i.setDataAndType(u, getContentResolver().getType(u));
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(Intent.createChooser(i, "Abrir con"));
        } catch (Exception e) { emit(ev("type", "local-file", "error", "Ninguna app de Android puede abrir este archivo.")); }
    }

    // ------------------------------------------------------------------ selector de Android
    @Override protected void onActivityResult(int rq, int res, Intent data) {
        Uri u = res == RESULT_OK && data != null ? data.getData() : null;
        if (rq == RQ_SAVE) {
            String id = savingId; savingId = null;
            if (u == null) { JSONObject d = pendingDl.remove(id); emit(ev("type", "download", "id", id, "status", "cancelada", "bytes", 0, "name", d == null ? "" : d.optString("name"))); }
            else { emit(ev("type", "download", "id", id, "status", "descargando", "bytes", 0, "name", pendingDl.get(id).optString("name"))); runDownload(id, u); }
        } else if (rq == RQ_PICK) {
            if (u == null) return;
            String name = u.getLastPathSegment(); long size = -1;
            Cursor c = null;
            try { c = getContentResolver().query(u, null, null, null, null); if (c != null && c.moveToFirst()) {
                int ni = c.getColumnIndex(OpenableColumns.DISPLAY_NAME), si = c.getColumnIndex(OpenableColumns.SIZE);
                if (ni >= 0) name = c.getString(ni); if (si >= 0 && !c.isNull(si)) size = c.getLong(si); } }
            catch (Exception ignored) {} finally { if (c != null) c.close(); }
            String mime = getContentResolver().getType(u); String text = null;
            if (mime != null && mime.startsWith("text/") && size >= 0 && size <= 65536) {
                try { InputStream in = getContentResolver().openInputStream(u); byte[] b = new byte[(int) size]; int off = 0, r;
                    while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r; in.close(); text = new String(b, 0, off, "UTF-8"); } catch (Exception ignored) {}
            }
            emit(ev("type", "local-file", "name", name, "mime", mime, "bytes", size, "ref", u.toString(), "text", text));
            log("archivo local elegido (" + mime + ", " + size + " bytes)");
        } else if (rq == RQ_OAUTHCFG) {
            if (u != null) drive.importConfig(u);
        }
    }

    // ------------------------------------------------------------------ puente para el escritorio local
    final class Bridge {
        boolean trusted() { return desktopReady; }
        void onUi(Runnable r) { ui.post(r); }

        @JavascriptInterface public String info() {
            ActivityManager am = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
            ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo(); am.getMemoryInfo(mi);
            String hint = sysprop("persist.usbtv.notbrowser.profile");
            return ev("platform", "android", "engine_version", engineVersion(), "android", Build.VERSION.RELEASE, "total_mib", mi.totalMem / 1048576L,
                    "low_ram", am.isLowRamDevice(), "profile_hint", hint == null || hint.isEmpty() ? null : hint, "online", online()).toString();
        }
        @JavascriptInterface public void surfaceOpen(final String id, final String url, final String rect, final boolean priv) {
            if (!trusted()) return;
            onUi(new Runnable() { public void run() {
                String l = url.toLowerCase(); if (!l.startsWith("https://") && !l.startsWith("http://")) return;
                WebView w = surfaces.get(id);
                if (w == null) { w = newSurface(id, priv); surfaces.put(id, w); privateSurf.put(id, priv); layer.addView(w, params(json(rect))); w.setVisibility(View.INVISIBLE); }
                w.loadUrl(url); NotBrowserActivity.log("superficie " + id + " carga " + Uri.parse(url).getHost() + (priv ? " (privada)" : "") + " vivas=" + surfaces.size());
            } });
        }
        @JavascriptInterface public void surfaceBounds(final String id, final String rect) {
            onUi(new Runnable() { public void run() { WebView w = surfaces.get(id); if (w != null) w.setLayoutParams(params(json(rect))); } });
        }
        @JavascriptInterface public void surfaceVisible(final String id, final boolean v) {
            onUi(new Runnable() { public void run() {
                WebView w = surfaces.get(id); if (w == null) return;
                w.setVisibility(v ? View.VISIBLE : View.INVISIBLE);
                if (v) { w.onResume(); w.bringToFront(); } else { w.onPause(); if (id.equals(focusedSurface)) returnToDesktop(id); }
            } });
        }
        @JavascriptInterface public void surfaceClose(final String id) { onUi(new Runnable() { public void run() { closeSurface(id); } }); }
        @JavascriptInterface public void surfaceSuspend(final String id) { surfaceClose(id); }
        @JavascriptInterface public void surfaceBack(final String id) { onUi(new Runnable() { public void run() { WebView w = surfaces.get(id); if (w != null && w.canGoBack()) w.goBack(); } }); }
        @JavascriptInterface public void surfaceForward(final String id) { onUi(new Runnable() { public void run() { WebView w = surfaces.get(id); if (w != null && w.canGoForward()) w.goForward(); } }); }
        @JavascriptInterface public void surfaceReload(final String id) { onUi(new Runnable() { public void run() { WebView w = surfaces.get(id); if (w != null) w.reload(); } }); }
        @JavascriptInterface public void surfaceFocus(final String id) {
            onUi(new Runnable() { public void run() { WebView w = surfaces.get(id); if (w != null && w.getVisibility() == View.VISIBLE) { focusedSurface = id; w.requestFocus(); NotBrowserActivity.log("foco en pagina " + id); } } });
        }
        @JavascriptInterface public void driveStatus() { if (trusted()) drive.status(); }
        @JavascriptInterface public void driveConnect() { if (trusted()) drive.connect(); }
        @JavascriptInterface public void driveCancel() { drive.cancel(); }
        @JavascriptInterface public void driveDisconnect() { if (trusted()) drive.disconnect(); }
        @JavascriptInterface public void driveList(String q, String page) { if (trusted()) drive.list(q, page); }
        @JavascriptInterface public void driveOpen(String id) { if (trusted()) drive.open(id); }
        @JavascriptInterface public void openExternal(final String url) {
            if (!trusted()) return;
            onUi(new Runnable() { public void run() { if (url.startsWith("https://")) NotBrowserActivity.this.openExternal(url); } });
        }
        @JavascriptInterface public void pickLocalFile() {
            onUi(new Runnable() { public void run() {
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("*/*");
                try { startActivityForResult(i, RQ_PICK); } catch (Exception e) { emit(ev("type", "local-file", "error", "No hay selector de archivos de Android.")); }
            } });
        }
        @JavascriptInterface public void openLocal(final String ref) { onUi(new Runnable() { public void run() { NotBrowserActivity.this.openLocal(ref); } }); }
        @JavascriptInterface public void downloadAccept(final String id) { downloadAccept2(id, 512); }
        @JavascriptInterface public void downloadAccept2(final String id, final int maxMib) { onUi(new Runnable() { public void run() { NotBrowserActivity.this.downloadAccept(id, maxMib); } }); }
        @JavascriptInterface public void downloadReject(String id) { pendingDl.remove(id); }
        @JavascriptInterface public void downloadCancel(String id) { AtomicBoolean c = dlCancel.get(id); if (c != null) c.set(true); }
        @JavascriptInterface public void importOAuthConfig() {
            onUi(new Runnable() { public void run() {
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("*/*");
                try { startActivityForResult(i, RQ_OAUTHCFG); } catch (Exception e) { NotBrowserActivity.log("sin selector para configuracion OAuth"); }
            } });
        }
        @JavascriptInterface public String memory() {
            ActivityManager am = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
            ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo(); am.getMemoryInfo(mi);
            return ev("pss_mib", pssMib(), "avail_mib", mi.availMem / 1048576L, "low", mi.lowMemory, "surfaces", surfaces.size()).toString();
        }
        @JavascriptInterface public boolean clearBrowsingData() { onUi(new Runnable() { public void run() { clearBrowsing(); } }); return true; }
        @JavascriptInterface public void exit() { onUi(new Runnable() { public void run() { NotBrowserActivity.log("salida al launcher"); moveTaskToBack(true); } }); }
        @JavascriptInterface public void log(String m) { NotBrowserActivity.log("js: " + (m == null ? "" : m.length() > 400 ? m.substring(0, 400) : m)); }
    }

    static JSONObject json(String s) { try { return new JSONObject(s); } catch (Exception e) { return new JSONObject(); } }

    static String sysprop(String k) {
        try { return (String) Class.forName("android.os.SystemProperties").getMethod("get", String.class).invoke(null, k); } catch (Exception e) { return null; }
    }
}
