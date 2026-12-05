import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import org.json.JSONArray;
import org.json.JSONObject;
import win.usbtv.notbrowser.oauth.*;

import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.URL;
import java.net.URLDecoder;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/** Pruebas JVM del adaptador OAuth/Drive de MI PC contra un servidor LOCAL que imita los endpoints de Google.
 * Evidencia de DESARROLLO: verifica PKCE S256, state, flujo para TV, renovación, revocación, ámbitos y Drive API.
 * NO acredita integración con Google real (eso exige el cliente OAuth del propietario y una cuenta de prueba). */
public class OAuthTest {
    static int pass = 0, fail = 0; static List<String> lines = new ArrayList<String>();
    static void check(String id, String name, boolean ok, String detail) {
        if (ok) pass++; else fail++;
        String l = (ok ? "PASA " : "FALLA ") + id + " " + name + (ok ? "" : " :: " + detail);
        System.out.println(l); lines.add(l);
    }
    interface T { void run() throws Exception; }
    static void t(String id, String name, T body) {
        try { body.run(); check(id, name, true, ""); } catch (Throwable e) { check(id, name, false, String.valueOf(e)); }
    }
    static void req(boolean c, String m) { if (!c) throw new AssertionError(m); }

    // ------------------------------------------------------------------ servidor simulado
    static Map<String, String> form(HttpExchange x) throws Exception {
        InputStream in = x.getRequestBody(); byte[] b = in.readAllBytes(); String s = new String(b, "UTF-8");
        if (x.getRequestURI().getRawQuery() != null) s = s.isEmpty() ? x.getRequestURI().getRawQuery() : s + "&" + x.getRequestURI().getRawQuery();
        Map<String, String> m = new HashMap<String, String>();
        for (String kv : s.split("&")) { int i = kv.indexOf('='); if (i > 0) m.put(URLDecoder.decode(kv.substring(0, i), "UTF-8"), URLDecoder.decode(kv.substring(i + 1), "UTF-8")); }
        return m;
    }
    static void send(HttpExchange x, int st, String body) throws Exception {
        byte[] b = body.getBytes("UTF-8"); x.getResponseHeaders().set("Content-Type", "application/json"); x.sendResponseHeaders(st, b.length);
        OutputStream o = x.getResponseBody(); o.write(b); o.close();
    }
    static String idToken(String email) {
        return "eyJhbGciOiJSUzI1NiJ9." + Pkce.Base64Url.encode(("{\"email\":\"" + email + "\"}").getBytes()) + ".firma";
    }

    static final AtomicInteger polls = new AtomicInteger();
    static volatile String devicePlan = "ok";            // ok | denied
    static volatile String lastChallenge, grantedScope = "openid https://www.googleapis.com/auth/drive.file https://www.googleapis.com/auth/userinfo.email";
    static volatile Map<String, String> lastToken, lastDrive; static volatile String lastAuth;
    static volatile boolean revoked;

    static HttpServer mock() throws Exception {
        HttpServer s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        s.createContext("/device/code", x -> { try { Map<String, String> f = form(x);
            if (!f.get("scope").contains("drive.file")) { send(x, 400, "{\"error\":\"invalid_scope\"}"); return; }
            send(x, 200, "{\"device_code\":\"DEV-123\",\"user_code\":\"ABCD-EFGH\",\"verification_url\":\"https://www.google.com/device\",\"expires_in\":1800,\"interval\":1}"); } catch (Exception e) { throw new RuntimeException(e); } });
        s.createContext("/token", x -> { try { Map<String, String> f = form(x); lastToken = f;
            String g = f.get("grant_type");
            if ("urn:ietf:params:oauth:grant-type:device_code".equals(g)) {
                int n = polls.incrementAndGet();
                if ("denied".equals(devicePlan)) { send(x, 403, "{\"error\":\"access_denied\"}"); return; }
                if (n == 1) { send(x, 428, "{\"error\":\"authorization_pending\"}"); return; }
                if (n == 2) { send(x, 403, "{\"error\":\"slow_down\"}"); return; }
                send(x, 200, "{\"access_token\":\"acceso-dispositivo\",\"refresh_token\":\"refresco-1\",\"expires_in\":3599,\"scope\":\"" + grantedScope + "\",\"id_token\":\"" + idToken("prueba@example.com") + "\"}");
            } else if ("authorization_code".equals(g)) {
                if (!"CODIGO-OK".equals(f.get("code"))) { send(x, 400, "{\"error\":\"invalid_grant\"}"); return; }
                if (lastChallenge == null || !lastChallenge.equals(Pkce.s256(f.get("code_verifier")))) { send(x, 400, "{\"error\":\"invalid_grant\",\"error_description\":\"code_verifier no coincide\"}"); return; }
                send(x, 200, "{\"access_token\":\"acceso-pkce\",\"refresh_token\":\"refresco-pkce\",\"expires_in\":3599,\"scope\":\"" + grantedScope + "\",\"id_token\":\"" + idToken("escritorio@example.com") + "\"}");
            } else if ("refresh_token".equals(g)) {
                send(x, 200, "{\"access_token\":\"acceso-renovado\",\"expires_in\":3599,\"scope\":\"" + grantedScope + "\"}");
            } else send(x, 400, "{\"error\":\"unsupported_grant_type\"}");
        } catch (Exception e) { throw new RuntimeException(e); } });
        s.createContext("/revoke", x -> { try { Map<String, String> f = form(x); revoked = f.get("token") != null; send(x, 200, "{}"); } catch (Exception e) { throw new RuntimeException(e); } });
        s.createContext("/drive/v3/files", x -> { try { lastAuth = x.getRequestHeaders().getFirst("Authorization"); lastDrive = form(x);
            if (!"Bearer acceso-dispositivo".equals(lastAuth) && !"Bearer acceso-renovado".equals(lastAuth)) { send(x, 401, "{\"error\":{\"code\":401}}"); return; }
            String path = x.getRequestURI().getPath();
            if (path.endsWith("/files")) send(x, 200, "{\"files\":[{\"id\":\"abc12345\",\"name\":\"notas.txt\",\"mimeType\":\"text/plain\"}],\"nextPageToken\":\"p2\"}");
            else if ("media".equals(lastDrive.get("alt"))) { byte[] b = "hola drive".getBytes(); x.sendResponseHeaders(200, b.length); x.getResponseBody().write(b); x.close(); }
            else send(x, 200, "{\"id\":\"abc12345\",\"name\":\"notas.txt\",\"mimeType\":\"text/plain\",\"size\":\"10\"}");
        } catch (Exception e) { throw new RuntimeException(e); } });
        s.start(); return s;
    }

    static OAuthConfig cfg(String type) throws Exception {
        return OAuthConfig.parse("{\"client_type\":\"" + type + "\",\"client_id\":\"123456789-abcdef.apps.googleusercontent.com\",\"client_secret\":\"no-confidencial\"}");
    }

    public static void main(String[] a) throws Exception {
        HttpServer srv = mock();
        Endpoints ep = Endpoints.local("http://127.0.0.1:" + srv.getAddress().getPort());
        GoogleOAuth.Sleeper fast = ms -> {};

        t("TNF005a", "PKCE S256: vector de prueba del RFC 7636 (apéndice B)", () ->
            req("E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM".equals(Pkce.s256("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk")), "challenge"));
        t("TNF005b", "PKCE: verifier de 43-128 caracteres, state aleatorio distinto cada vez", () -> {
            Pkce p1 = Pkce.create(), p2 = Pkce.create();
            req(p1.verifier.length() >= 43 && p1.verifier.length() <= 128 && p1.verifier.matches("[A-Za-z0-9_-]+"), "verifier " + p1.verifier.length());
            req(!p1.state.equals(p2.state) && !p1.verifier.equals(p2.verifier), "aleatoriedad");
        });
        t("TNF007a", "Configuración: rechaza ámbito amplio drive (no mínimo)", () -> {
            try { OAuthConfig.parse("{\"client_id\":\"1-a.apps.googleusercontent.com\",\"scopes\":[\"https://www.googleapis.com/auth/drive\"]}"); req(false, "aceptó drive"); }
            catch (OAuthConfig.ConfigException e) { req(e.getMessage().contains("no permitido"), e.getMessage()); }
        });
        t("TNF007b", "Configuración: acepta el JSON de Google Cloud {installed:{...}} y usa ámbitos mínimos", () -> {
            OAuthConfig c = OAuthConfig.parse("{\"installed\":{\"client_id\":\"1-a.apps.googleusercontent.com\",\"client_secret\":\"x\"}}");
            req(c.scopeString().equals("openid email https://www.googleapis.com/auth/drive.file"), c.scopeString());
        });

        t("TF100", "Flujo para TV: código de usuario y URL oficial; pendiente -> slow_down -> tokens", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("tv"), ep, fast);
            GoogleOAuth.DeviceCode dc = g.startDevice();
            req("ABCD-EFGH".equals(dc.userCode) && dc.verificationUrl.equals("https://www.google.com/device"), "código");
            polls.set(0); devicePlan = "ok";
            TokenSet ts = g.pollDevice(dc, new AtomicBoolean(false), System.currentTimeMillis());
            req(polls.get() == 3, "sondeos " + polls.get());
            req("acceso-dispositivo".equals(ts.accessToken) && "refresco-1".equals(ts.refreshToken), "tokens");
            req("prueba@example.com".equals(ts.accountLabel), "cuenta " + ts.accountLabel);
            req("urn:ietf:params:oauth:grant-type:device_code".equals(lastToken.get("grant_type")) && "DEV-123".equals(lastToken.get("device_code")), "grant");
        });
        t("TF101", "Cancelar la conexión no produce token", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("tv"), ep, fast);
            GoogleOAuth.DeviceCode dc = g.startDevice(); polls.set(0);
            try { g.pollDevice(dc, new AtomicBoolean(true), System.currentTimeMillis()); req(false, "no canceló"); }
            catch (GoogleOAuth.OAuthError e) { req("cancelado".equals(e.code), e.code); }
            req(polls.get() == 0, "sondeó tras cancelar");
        });
        t("TF101b", "Rechazo en Google (access_denied) informado sin token", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("tv"), ep, fast); devicePlan = "denied";
            try { g.pollDevice(g.startDevice(), new AtomicBoolean(false), System.currentTimeMillis()); req(false, "sin error"); }
            catch (GoogleOAuth.OAuthError e) { req("access_denied".equals(e.code), e.code); } finally { devicePlan = "ok"; }
        });

        t("TNF005c", "Código + PKCE: URL de autorización con S256, state y redirección 127.0.0.1", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("desktop"), ep, fast);
            GoogleOAuth.Loopback lb = g.startLoopback();
            req(lb.authUrl.contains("code_challenge_method=S256") && lb.authUrl.contains("code_challenge=" + lb.pkce.challenge) && lb.authUrl.contains("state=" + lb.pkce.state), lb.authUrl);
            req(lb.redirectUri.startsWith("http://127.0.0.1:"), lb.redirectUri);
            req(!lb.authUrl.contains("client_secret"), "secreto en URL");
            lb.close();
        });
        t("TNF005d", "Simular callback alterado: state distinto se rechaza", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("desktop"), ep, fast);
            final GoogleOAuth.Loopback lb = g.startLoopback();
            new Thread(() -> { try { Thread.sleep(100); hit(lb.redirectUri + "/?state=ALTERADO&code=CODIGO-OK"); } catch (Exception ignored) {} }).start();
            try { lb.awaitCode(5000); req(false, "aceptó state alterado"); }
            catch (GoogleOAuth.OAuthError e) { req("state_invalido".equals(e.code), e.code); }
        });
        t("TNF005e", "Callback correcto: el token endpoint recibe un code_verifier cuyo S256 coincide", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("desktop"), ep, fast);
            final GoogleOAuth.Loopback lb = g.startLoopback(); lastChallenge = lb.pkce.challenge;
            new Thread(() -> { try { Thread.sleep(100); hit(lb.redirectUri + "/favicon.ico"); hit(lb.redirectUri + "/?state=" + lb.pkce.state + "&code=CODIGO-OK&scope=x"); } catch (Exception ignored) {} }).start();
            String code = lb.awaitCode(5000); req("CODIGO-OK".equals(code), code);
            TokenSet ts = lb.exchange(code);
            req("acceso-pkce".equals(ts.accessToken) && "escritorio@example.com".equals(ts.accountLabel), "tokens");
            req(lb.redirectUri.equals(lastToken.get("redirect_uri")) && lastToken.get("code_verifier").equals(lb.pkce.verifier), "parámetros");
        });
        t("TNF005f", "Callback con error=access_denied se informa como cancelación", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("desktop"), ep, fast);
            final GoogleOAuth.Loopback lb = g.startLoopback();
            new Thread(() -> { try { Thread.sleep(100); hit(lb.redirectUri + "/?state=" + lb.pkce.state + "&error=access_denied"); } catch (Exception ignored) {} }).start();
            try { lb.awaitCode(5000); req(false, "sin error"); } catch (GoogleOAuth.OAuthError e) { req("access_denied".equals(e.code), e.code); }
        });
        t("KRI009", "Ámbito no pedido concedido por el servidor: se rechaza la sesión", () -> {
            String prev = grantedScope; grantedScope = "https://www.googleapis.com/auth/drive";
            try { GoogleOAuth g = new GoogleOAuth(cfg("tv"), ep, fast); polls.set(2); g.pollDevice(g.startDevice(), new AtomicBoolean(false), System.currentTimeMillis()); req(false, "aceptó drive completo"); }
            catch (GoogleOAuth.OAuthError e) { req("ambito_excesivo".equals(e.code), e.code); } finally { grantedScope = prev; }
        });

        t("TF104", "Drive: lista con Bearer y consulta por defecto trashed = false", () -> {
            JSONObject r = new DriveApi(ep).list("acceso-dispositivo", "", null);
            req(DriveApi.files(r).length() == 1 && "p2".equals(r.optString("nextPageToken")), r.toString());
            req("trashed = false".equals(lastDrive.get("q")) && lastDrive.get("pageToken") == null, String.valueOf(lastDrive));
        });
        t("TF105", "Drive: búsqueda escapa comillas y barras (sin inyección en q)", () -> {
            new DriveApi(ep).list("acceso-dispositivo", "o'reilly \\ x", "p2");
            req("name contains 'o\\'reilly \\\\ x' and trashed = false".equals(lastDrive.get("q")), lastDrive.get("q"));
            req("p2".equals(lastDrive.get("pageToken")), "página");
        });
        t("TF106", "Drive: abrir archivo descarga contenido limitado; id inválido rechazado", () -> {
            DriveApi d = new DriveApi(ep);
            req("hola drive".equals(new String(d.content("acceso-dispositivo", "abc12345"))), "contenido");
            try { d.meta("acceso-dispositivo", "../../x"); req(false, "aceptó id inválido"); } catch (DriveApi.ApiError e) { req(e.status == 400, "" + e.status); }
        });
        t("TF104b", "Drive: token vencido (401) se informa", () -> {
            try { new DriveApi(ep).list("acceso-viejo", "", null); req(false, "sin error"); } catch (DriveApi.ApiError e) { req(e.status == 401, "" + e.status); }
        });
        t("TF107", "Renovar y revocar: refresh conserva cuenta; revoke envía el refresh token", () -> {
            GoogleOAuth g = new GoogleOAuth(cfg("tv"), ep, fast);
            TokenSet t0 = new TokenSet("acceso-x", "refresco-1", 0, "openid https://www.googleapis.com/auth/drive.file", null); t0.accountLabel = "prueba@example.com";
            TokenSet t1 = g.refresh(t0);
            req("acceso-renovado".equals(t1.accessToken) && "refresco-1".equals(t1.refreshToken) && "prueba@example.com".equals(t1.accountLabel), "refresh");
            revoked = false; req(g.revoke(t1) && revoked, "revoke");
        });
        t("TNF004", "Registro redactado: no deja tokens, códigos ni correos completos", () -> {
            String s = Redact.apply("token=" + "ya" + "29.ABC refresh 1/" + "/xyz {\"access_token\":\"ya" + "29.q\",\"device_code\":\"DEV-123\"} Bearer abc.def code=4/xyz id eyJa.eyJb.c de prueba@example.com");
            req(!s.contains("ya29.") && !s.contains("1//xyz") && !s.contains("DEV-123") && !s.contains("4/xyz") && !s.contains("eyJb") && !s.contains("prueba@") && s.contains("p***@example.com"), s);
        });
        t("TNF004b", "Http exige HTTPS fuera de 127.0.0.1", () -> {
            try { Http.get("http://example.com/x", null, 10); req(false, "aceptó http"); } catch (java.io.IOException e) { req(e.getMessage().contains("HTTPS"), e.getMessage()); }
        });
        t("TNF004c", "TokenSet serializado no incluye id_token y se recupera", () -> {
            TokenSet t0 = new TokenSet("ya29.a", "1//b", 123, "s", idToken("c@d.cl"));
            String j = t0.toJson(); req(!j.contains("eyJ"), j);
            TokenSet t1 = TokenSet.fromJson(j); req("ya29.a".equals(t1.accessToken) && "c@d.cl".equals(t1.accountLabel), j);
        });

        srv.stop(0);
        System.out.println("\n" + pass + "/" + (pass + fail) + " pruebas PASA");
        JSONObject out = new JSONObject();
        out.put("suite", "notbrowser-oauth-drive-jvm"); out.put("tipo_evidencia", "desarrollo (JVM + servidor local que imita Google)");
        out.put("pasa", pass); out.put("falla", fail); out.put("resultados", new JSONArray(lines));
        if (a.length > 0) java.nio.file.Files.write(java.nio.file.Paths.get(a[0]), (out.toString(2) + "\n").getBytes("UTF-8"));
        System.exit(fail == 0 ? 0 : 1);
    }

    static void hit(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(java.net.Proxy.NO_PROXY);
        c.setConnectTimeout(2000); c.setReadTimeout(2000);
        try { c.getResponseCode(); } catch (Exception ignored) {} finally { c.disconnect(); }
    }
}
