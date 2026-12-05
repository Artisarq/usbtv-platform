package win.usbtv.notbrowser;

import android.content.Intent;
import android.net.Uri;
import android.util.Base64;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.concurrent.atomic.AtomicBoolean;

import win.usbtv.notbrowser.oauth.DriveApi;
import win.usbtv.notbrowser.oauth.Endpoints;
import win.usbtv.notbrowser.oauth.GoogleOAuth;
import win.usbtv.notbrowser.oauth.OAuthConfig;
import win.usbtv.notbrowser.oauth.Redact;
import win.usbtv.notbrowser.oauth.TokenSet;

/** MI PC → adaptador OAuth/Drive (D67). Modo API solo con cliente OAuth configurado; si no, modo enlace oficial.
 * Nunca entrega tokens al escritorio: solo estado, etiqueta de cuenta y metadatos de archivos. */
final class DriveController {
    /** Lugares donde se busca la configuración, en orden. Ninguno está en el APK ni en GitHub. */
    static final String[] CONFIG_PATHS = {"/usbtv/config/notbrowser-oauth.json", "/sdcard/USBTV/notbrowser-oauth.json"};
    final NotBrowserActivity a;
    final TokenVault vault;
    final DriveApi api = new DriveApi(Endpoints.GOOGLE);
    volatile AtomicBoolean cancel = new AtomicBoolean(false);
    volatile GoogleOAuth.Loopback loopback;
    volatile boolean busy = false;

    DriveController(NotBrowserActivity a) { this.a = a; this.vault = new TokenVault(a); }

    File privateConfig() { return new File(a.getFilesDir(), "notbrowser-oauth.json"); }

    OAuthConfig config() throws OAuthConfig.ConfigException {
        File f = privateConfig();
        String txt = read(f);
        if (txt == null) for (String p : CONFIG_PATHS) { txt = read(new File(p)); if (txt != null) break; }
        if (txt == null) return null;
        return OAuthConfig.parse(txt);
    }

    static String read(File f) {
        try { if (!f.isFile() || f.length() > 65536) return null; byte[] b = new byte[(int) f.length()]; FileInputStream in = new FileInputStream(f);
            int off = 0, r; while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r; in.close(); return new String(b, 0, off, "UTF-8"); }
        catch (Exception e) { return null; }
    }

    void emit(Object... kv) { JSONObject e = NotBrowserActivity.ev(kv); try { e.put("type", "drive"); } catch (Exception ignored) {} a.emit(e); }

    void status() {
        a.io.execute(new Runnable() { public void run() {
            TokenSet t = vault.load();
            if (t != null) { emit("state", "connected", "mode", "api", "account", t.accountLabel, "keystore", vault.keystoreOk); return; }
            try {
                OAuthConfig c = config();
                if (c == null) emit("state", "no-config", "mode", "enlace", "reason", "No se encontró notbrowser-oauth.json. Con un cliente OAuth gratuito de Google (tipo TV y dispositivos de entrada limitada) MI PC puede listar archivos.");
                else emit("state", "disconnected", "mode", "api", "client_type", c.clientType);
            } catch (OAuthConfig.ConfigException e) {
                emit("state", "no-config", "mode", "enlace", "reason", "La configuración OAuth no es válida: " + e.getMessage());
            }
        } });
    }

    void connect() {
        if (busy) return;
        final OAuthConfig c;
        try { c = config(); } catch (OAuthConfig.ConfigException e) { emit("state", "no-config", "mode", "enlace", "reason", e.getMessage()); return; }
        if (c == null) { status(); return; }
        if (!a.online()) { emit("state", "error", "error", "sin conexión a Internet"); return; }
        cancel = new AtomicBoolean(false); busy = true;
        final AtomicBoolean myCancel = cancel;
        final GoogleOAuth g = new GoogleOAuth(c, Endpoints.GOOGLE, new GoogleOAuth.Sleeper() { public void sleep(long ms) throws InterruptedException { Thread.sleep(ms); } });
        a.io.execute(new Runnable() { public void run() {
            try {
                TokenSet t;
                if ("desktop".equals(c.clientType)) {
                    loopback = g.startLoopback();
                    final String url = loopback.authUrl;
                    final boolean[] opened = {false};
                    final Object lock = new Object();
                    a.ui.post(new Runnable() { public void run() { Intent i = a.externalBrowser(url); if (i != null) { a.startActivity(i); opened[0] = true; } synchronized (lock) { lock.notifyAll(); } } });
                    synchronized (lock) { lock.wait(5000); }
                    if (!opened[0]) { loopback.close(); throw new GoogleOAuth.OAuthError("sin_navegador", "este equipo no tiene un navegador externo; use un cliente OAuth de tipo TV"); }
                    emit("state", "pending", "mode", "api", "device", null, "message", "Complete la autorización en el navegador.");
                    t = loopback.exchange(loopback.awaitCode(5 * 60 * 1000));
                } else {
                    GoogleOAuth.DeviceCode dc = g.startDevice();
                    emit("state", "pending", "mode", "api", "device", NotBrowserActivity.ev("user_code", dc.userCode, "verification_url", dc.verificationUrl, "expires_in", dc.expiresIn));
                    NotBrowserActivity.log("mi pc: esperando autorizacion en " + dc.verificationUrl);
                    t = g.pollDevice(dc, myCancel, System.currentTimeMillis());
                }
                if (myCancel.get()) throw new GoogleOAuth.OAuthError("cancelado", "cancelado");
                t.accountLabel = g.accountLabel(t);
                vault.save(t);
                NotBrowserActivity.log("mi pc: conectada " + t.accountLabel + " ambitos=" + t.scope + " keystore=" + vault.keystoreOk);
                emit("state", "connected", "mode", "api", "account", t.accountLabel, "keystore", vault.keystoreOk,
                        "error", vault.keystoreOk ? null : "El almacén de claves de Android no está disponible: la sesión no se guardará al cerrar NotBrowser.");
                list("", "");
            } catch (GoogleOAuth.OAuthError e) {
                NotBrowserActivity.log("mi pc: " + e.code + " " + e.getMessage());
                if ("cancelado".equals(e.code)) emit("state", "disconnected", "mode", "api", "device", null);
                else emit("state", "error", "mode", "api", "error", e.getMessage(), "device", null);
            } catch (Exception e) {
                NotBrowserActivity.log("mi pc: error " + Redact.apply(String.valueOf(e)));
                emit("state", "error", "mode", "api", "error", "no se pudo conectar (" + e.getClass().getSimpleName() + ")", "device", null);
            } finally { busy = false; loopback = null; }
        } });
    }

    void cancel() {
        cancel.set(true);
        GoogleOAuth.Loopback lb = loopback; if (lb != null) lb.close();
        if (vault.load() == null) emit("state", "disconnected", "mode", "api", "device", null);
        NotBrowserActivity.log("mi pc: conexion cancelada (sin token)");
    }

    void disconnect() {
        a.io.execute(new Runnable() { public void run() {
            TokenSet t = vault.load(); boolean revoked = false;
            try {
                OAuthConfig c = config();
                if (t != null && c != null && a.online()) revoked = new GoogleOAuth(c, Endpoints.GOOGLE, null).revoke(t);
            } catch (Exception ignored) {}
            vault.clear();
            NotBrowserActivity.log("mi pc: desconectada revocado=" + revoked);
            emit("state", "disconnected", "mode", "api", "account", null, "files", new JSONArray(), "revoked", revoked,
                    "message", revoked ? "Acceso revocado en Google y tokens borrados." : "Tokens borrados de este equipo. No se pudo confirmar la revocación en Google (sin red o sin respuesta).");
        } });
    }

    /** Token vigente: renueva si venció; si Google rechaza la renovación, borra la sesión. */
    TokenSet fresh() throws Exception {
        TokenSet t = vault.load();
        if (t == null) return null;
        if (!t.expired(System.currentTimeMillis())) return t;
        OAuthConfig c = config(); if (c == null) return t;
        try { TokenSet n = new GoogleOAuth(c, Endpoints.GOOGLE, null).refresh(t); vault.save(n); return n; }
        catch (GoogleOAuth.OAuthError e) { if ("invalid_grant".equals(e.code)) vault.clear(); throw e; }
    }

    void list(final String q, final String page) {
        a.io.execute(new Runnable() { public void run() {
            try {
                TokenSet t = fresh();
                if (t == null) { status(); return; }
                if (!a.online()) { emit("state", "connected", "account", t.accountLabel, "error", "Sin conexión: no se puede consultar Drive."); return; }
                JSONObject r;
                try { r = api.list(t.accessToken, q, page); }
                catch (DriveApi.ApiError e) { if (e.status != 401) throw e; vault.save(t = forceRefresh(t)); r = api.list(t.accessToken, q, page); }
                emit("state", "connected", "account", t.accountLabel, "files", DriveApi.files(r), "next", r.optString("nextPageToken", null), "query", q, "error", null, "preview", null);
            } catch (Exception e) {
                NotBrowserActivity.log("drive list: " + Redact.apply(String.valueOf(e)));
                if (vault.load() == null) emit("state", "disconnected", "error", "La sesión de Google venció o fue revocada. Conecte de nuevo.");
                else emit("state", "connected", "error", "Drive no respondió: " + e.getMessage());
            }
        } });
    }

    TokenSet forceRefresh(TokenSet t) throws Exception {
        OAuthConfig c = config(); if (c == null) throw new IllegalStateException("sin configuración");
        return new GoogleOAuth(c, Endpoints.GOOGLE, null).refresh(t);
    }

    void open(final String id) {
        a.io.execute(new Runnable() { public void run() {
            try {
                TokenSet t = fresh(); if (t == null) { status(); return; }
                JSONObject m = api.meta(t.accessToken, id);
                String mime = m.optString("mimeType", ""), name = m.optString("name");
                long size = m.optLong("size", -1);
                JSONObject pv;
                if (size >= 0 && size <= DriveApi.MAX_PREVIEW && (mime.startsWith("text/") || mime.equals("application/json"))) {
                    String txt = new String(api.content(t.accessToken, id), "UTF-8");
                    pv = NotBrowserActivity.ev("name", name, "text", txt.length() > 200000 ? txt.substring(0, 200000) : txt);
                } else if (size >= 0 && size <= DriveApi.MAX_PREVIEW && (mime.equals("image/png") || mime.equals("image/jpeg") || mime.equals("image/webp") || mime.equals("image/gif"))) {
                    pv = NotBrowserActivity.ev("name", name, "image", "data:" + mime + ";base64," + Base64.encodeToString(api.content(t.accessToken, id), Base64.NO_WRAP));
                } else {
                    final String link = m.optString("webViewLink", "https://drive.google.com/");
                    pv = NotBrowserActivity.ev("name", name, "link", link, "message", "Este tipo de archivo (" + mime + ") se abre en la página oficial de Google Drive: " + link);
                    a.ui.post(new Runnable() { public void run() { if (link.startsWith("https://")) a.openExternal(link); } });
                }
                emit("state", "connected", "account", t.accountLabel, "preview", pv);
                NotBrowserActivity.log("drive: abierto archivo " + mime);
            } catch (Exception e) { emit("state", "connected", "error", "No se pudo abrir el archivo: " + e.getMessage()); }
        } });
    }

    void importConfig(final Uri u) {
        a.io.execute(new Runnable() { public void run() {
            try {
                InputStream in = a.getContentResolver().openInputStream(u);
                byte[] b = new byte[65537]; int off = 0, r; while (off < b.length && (r = in.read(b, off, b.length - off)) > 0) off += r; in.close();
                if (off > 65536) throw new OAuthConfig.ConfigException("archivo demasiado grande");
                String txt = new String(b, 0, off, "UTF-8");
                OAuthConfig.parse(txt);
                FileOutputStream out = new FileOutputStream(privateConfig()); out.write(txt.getBytes("UTF-8")); out.close();
                NotBrowserActivity.log("mi pc: configuracion OAuth importada");
                status();
            } catch (Exception e) { emit("state", "no-config", "mode", "enlace", "reason", "No se pudo importar la configuración: " + e.getMessage()); }
        } });
    }
}
