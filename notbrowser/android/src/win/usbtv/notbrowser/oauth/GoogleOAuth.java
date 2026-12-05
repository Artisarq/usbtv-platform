package win.usbtv.notbrowser.oauth;

import org.json.JSONObject;

import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

/** OAuth 2.0 oficial de Google para MI PC (R079, sección 139).
 *  - Flujo para TV y dispositivos de entrada limitada (RFC 8628): la persona autoriza en google.com/device desde su
 *    teléfono o computador. Es el flujo que Google ofrece para televisores sin navegador; las credenciales nunca se
 *    escriben en el televisor. Google admite en él solo openid, email, profile, drive.file y drive.appdata.
 *  - Authorization Code + PKCE S256 + state con redirección de bucle local (127.0.0.1), para clientes "App de escritorio",
 *    cuando el perfil tiene un navegador externo compatible. La página de Google se abre en ese navegador, nunca en un
 *    WebView incrustado (Google lo bloquea con disallowed_useragent y la directiva lo prohíbe). */
public final class GoogleOAuth {
    public interface Sleeper { void sleep(long ms) throws InterruptedException; }

    public static final class OAuthError extends Exception {
        public final String code;
        public OAuthError(String code, String msg) { super(msg); this.code = code; }
    }

    public static final class DeviceCode {
        public final String deviceCode, userCode, verificationUrl; public final int expiresIn, interval;
        DeviceCode(String d, String u, String v, int e, int i) { deviceCode = d; userCode = u; verificationUrl = v; expiresIn = e; interval = i; }
    }

    final OAuthConfig cfg; final Endpoints ep; final Sleeper sleeper;

    public GoogleOAuth(OAuthConfig cfg, Endpoints ep, Sleeper sleeper) { this.cfg = cfg; this.ep = ep; this.sleeper = sleeper; }

    static JSONObject json(Http.Response r) throws OAuthError {
        try { return new JSONObject(r.text()); } catch (Exception e) { throw new OAuthError("respuesta_invalida", "respuesta no JSON (HTTP " + r.status + ")"); }
    }

    // ---------------------------------------------------------------- flujo para TV (RFC 8628)
    public DeviceCode startDevice() throws Exception {
        Http.Response r = Http.postForm(ep.deviceCode, Http.params("client_id", cfg.clientId, "scope", cfg.scopeString()));
        JSONObject o = json(r);
        if (r.status != 200) throw new OAuthError(o.optString("error", "http_" + r.status), o.optString("error_description", "no se pudo iniciar la autorización"));
        String url = o.optString("verification_url", o.optString("verification_uri", ""));
        if (!url.startsWith("https://")) throw new OAuthError("verificacion_invalida", "la dirección de verificación no es HTTPS");
        return new DeviceCode(o.getString("device_code"), o.getString("user_code"), url, o.optInt("expires_in", 1800), Math.max(1, o.optInt("interval", 5)));
    }

    public TokenSet pollDevice(DeviceCode dc, AtomicBoolean cancel, long nowMs) throws Exception {
        long deadline = nowMs + dc.expiresIn * 1000L, elapsed = 0;
        int interval = dc.interval;
        while (true) {
            if (cancel.get()) throw new OAuthError("cancelado", "la persona canceló la conexión");
            if (nowMs + elapsed >= deadline) throw new OAuthError("expired_token", "el código venció");
            sleeper.sleep(interval * 1000L); elapsed += interval * 1000L;
            if (cancel.get()) throw new OAuthError("cancelado", "la persona canceló la conexión");
            Http.Response r = Http.postForm(ep.token, Http.params("client_id", cfg.clientId, "client_secret", cfg.clientSecret,
                    "device_code", dc.deviceCode, "grant_type", "urn:ietf:params:oauth:grant-type:device_code"));
            JSONObject o = json(r);
            if (r.status == 200 && o.has("access_token")) return checked(TokenSet.fromTokenResponse(o, null, System.currentTimeMillis()));
            String err = o.optString("error", "http_" + r.status);
            if ("authorization_pending".equals(err)) continue;
            if ("slow_down".equals(err)) { interval += 5; continue; }
            if ("access_denied".equals(err)) throw new OAuthError(err, "la persona rechazó el acceso en Google");
            if ("expired_token".equals(err)) throw new OAuthError(err, "el código venció");
            throw new OAuthError(err, o.optString("error_description", "error de autorización"));
        }
    }

    // ---------------------------------------------------------------- código de autorización + PKCE (bucle local)
    public final class Loopback {
        public final Pkce pkce = Pkce.create();
        public final ServerSocket server;
        public final String redirectUri, authUrl;

        Loopback() throws Exception {
            server = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"));
            redirectUri = "http://127.0.0.1:" + server.getLocalPort();
            authUrl = ep.authorize + "?" + Http.form(Http.params("client_id", cfg.clientId, "redirect_uri", redirectUri, "response_type", "code",
                    "scope", cfg.scopeString(), "code_challenge", pkce.challenge, "code_challenge_method", "S256", "state", pkce.state,
                    "access_type", "offline"));
        }

        /** Espera la redirección de Google. Rechaza state alterado, errores y peticiones ajenas. */
        public String awaitCode(int timeoutMs) throws Exception {
            server.setSoTimeout(timeoutMs);
            try {
                while (true) {
                    Socket s = server.accept();
                    try {
                        InputStream in = s.getInputStream();
                        StringBuilder line = new StringBuilder(); int ch;
                        while ((ch = in.read()) > 0 && ch != '\n' && line.length() < 8192) line.append((char) ch);
                        String[] parts = line.toString().trim().split(" ");
                        if (parts.length < 2 || !"GET".equals(parts[0])) { reply(s, 400, "Petición no válida."); continue; }
                        String target = parts[1];
                        int q = target.indexOf('?');
                        if (q < 0) { reply(s, 404, "Sin parámetros."); continue; } // p. ej. /favicon.ico
                        Map<String, String> p = query(target.substring(q + 1));
                        if (!Pkce.stateMatches(pkce.state, p.get("state"))) { reply(s, 400, "Respuesta rechazada: el valor state no coincide."); throw new OAuthError("state_invalido", "state alterado o ausente"); }
                        if (p.containsKey("error")) { reply(s, 200, "Conexión cancelada. Puede volver al televisor."); throw new OAuthError(p.get("error"), "Google devolvió " + p.get("error")); }
                        String code = p.get("code");
                        if (code == null || code.isEmpty()) { reply(s, 400, "Falta el código."); throw new OAuthError("sin_codigo", "respuesta sin código"); }
                        reply(s, 200, "Listo. Puede cerrar esta página y volver al televisor.");
                        return code;
                    } finally { try { s.close(); } catch (Exception ignored) {} }
                }
            } finally { try { server.close(); } catch (Exception ignored) {} }
        }

        public TokenSet exchange(String code) throws Exception {
            Http.Response r = Http.postForm(ep.token, Http.params("code", code, "client_id", cfg.clientId, "client_secret", cfg.clientSecret,
                    "redirect_uri", redirectUri, "grant_type", "authorization_code", "code_verifier", pkce.verifier));
            JSONObject o = json(r);
            if (r.status != 200 || !o.has("access_token")) throw new OAuthError(o.optString("error", "http_" + r.status), o.optString("error_description", "intercambio rechazado"));
            return checked(TokenSet.fromTokenResponse(o, null, System.currentTimeMillis()));
        }

        public void close() { try { server.close(); } catch (Exception ignored) {} }
    }

    public Loopback startLoopback() throws Exception { return new Loopback(); }

    static void reply(Socket s, int status, String msg) throws java.io.IOException {
        byte[] body = ("<!DOCTYPE html><meta charset=utf-8><title>NotBrowser</title><p style=\"font:20px sans-serif\">" + msg + "</p>").getBytes("UTF-8");
        OutputStream o = s.getOutputStream();
        o.write(("HTTP/1.1 " + status + " OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: " + body.length + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n").getBytes("US-ASCII"));
        o.write(body); o.flush();
    }

    static Map<String, String> query(String q) throws Exception {
        Map<String, String> m = new HashMap<String, String>();
        for (String kv : q.split("&")) {
            int i = kv.indexOf('=');
            if (i > 0) m.put(URLDecoder.decode(kv.substring(0, i), "UTF-8"), URLDecoder.decode(kv.substring(i + 1), "UTF-8"));
        }
        return m;
    }

    // ---------------------------------------------------------------- renovación, revocación y comprobación de ámbitos
    TokenSet checked(TokenSet t) throws OAuthError {
        if (t.scope != null && !t.scope.isEmpty()) {
            for (String s : t.scope.split(" ")) if (!s.isEmpty() && !OAuthConfig.ALLOWED.contains(s) && !s.endsWith("/userinfo.email") && !s.endsWith("/userinfo.profile"))
                throw new OAuthError("ambito_excesivo", "Google concedió un ámbito no pedido: " + s);
            if (!t.hasScope(OAuthConfig.SCOPE_DRIVE_FILE)) throw new OAuthError("sin_drive", "la persona no concedió acceso a archivos (drive.file)");
        }
        return t;
    }

    public TokenSet refresh(TokenSet t) throws Exception {
        if (t.refreshToken == null) throw new OAuthError("sin_refresh", "la sesión venció: conecte de nuevo");
        Http.Response r = Http.postForm(ep.token, Http.params("client_id", cfg.clientId, "client_secret", cfg.clientSecret,
                "refresh_token", t.refreshToken, "grant_type", "refresh_token"));
        JSONObject o = json(r);
        if (r.status != 200) throw new OAuthError(o.optString("error", "http_" + r.status), "no se pudo renovar la sesión");
        TokenSet n = TokenSet.fromTokenResponse(o, t.refreshToken, System.currentTimeMillis());
        if (n.accountLabel == null) n.accountLabel = t.accountLabel;
        return n;
    }

    /** Revoca en Google (refresh token si existe: revoca toda la concesión). Devuelve true si Google respondió 200. */
    public boolean revoke(TokenSet t) {
        String tok = t.refreshToken != null ? t.refreshToken : t.accessToken;
        try { return Http.postForm(ep.revoke, Http.params("token", tok)).status == 200; } catch (Exception e) { return false; }
    }

    /** Correo de la cuenta si el id_token no lo trajo. */
    public String accountLabel(TokenSet t) {
        if (t.accountLabel != null) return t.accountLabel;
        try { Http.Response r = Http.get(ep.userinfo, t.accessToken, 65536); if (r.status == 200) return new JSONObject(r.text()).optString("email", null); }
        catch (Exception ignored) {}
        return null;
    }

    public static String enc(String s) { try { return URLEncoder.encode(s, "UTF-8"); } catch (Exception e) { return s; } }
}
