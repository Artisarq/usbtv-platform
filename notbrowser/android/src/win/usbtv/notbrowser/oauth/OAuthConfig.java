package win.usbtv.notbrowser.oauth;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Configuración del cliente OAuth de Google para MI PC.
 * No viaja en el APK ni en GitHub: el propietario la crea gratis en Google Cloud y la copia al equipo
 * (archivo notbrowser-oauth.json importado con el selector de Android o puesto en /usbtv/config/).
 * Google entrega un client_secret también para clientes "TV y dispositivos de entrada limitada" y "App de escritorio";
 * Google indica que en apps instaladas ese valor no se trata como secreto. Aun así no se incluye en el APK. */
public final class OAuthConfig {
    public static final String SCOPE_DRIVE_FILE = "https://www.googleapis.com/auth/drive.file";
    /** Ámbitos permitidos (KRI009, RNF007): mínimos para mostrar la cuenta y trabajar con archivos elegidos. */
    public static final Set<String> ALLOWED = new HashSet<String>(Arrays.asList("openid", "email", "profile", SCOPE_DRIVE_FILE));
    public static final List<String> DEFAULT_SCOPES = Arrays.asList("openid", "email", SCOPE_DRIVE_FILE);

    public final String provider, clientType, clientId, clientSecret;
    public final List<String> scopes;

    private OAuthConfig(String provider, String clientType, String clientId, String clientSecret, List<String> scopes) {
        this.provider = provider; this.clientType = clientType; this.clientId = clientId; this.clientSecret = clientSecret; this.scopes = scopes;
    }

    public static OAuthConfig parse(String json) throws ConfigException {
        JSONObject o;
        try { o = new JSONObject(json); } catch (Exception e) { throw new ConfigException("el archivo no es JSON válido"); }
        // también se acepta el JSON que descarga Google Cloud: {"installed": {...}}
        if (o.has("installed")) o = o.optJSONObject("installed");
        String provider = o.optString("provider", "google");
        if (!"google".equals(provider)) throw new ConfigException("proveedor no soportado: " + provider);
        String id = o.optString("client_id", "");
        if (!id.matches("[0-9]+-[a-z0-9]+\\.apps\\.googleusercontent\\.com")) throw new ConfigException("client_id con formato inesperado");
        String type = o.optString("client_type", "tv");
        if (!"tv".equals(type) && !"desktop".equals(type)) throw new ConfigException("client_type debe ser tv o desktop");
        String secret = o.optString("client_secret", null);
        List<String> scopes = new ArrayList<String>();
        JSONArray a = o.optJSONArray("scopes");
        if (a == null) scopes.addAll(DEFAULT_SCOPES);
        else for (int i = 0; i < a.length(); i++) {
            String s = a.optString(i);
            if (!ALLOWED.contains(s)) throw new ConfigException("ámbito no permitido por la política de USBTV: " + s);
            scopes.add(s);
        }
        if (!scopes.contains(SCOPE_DRIVE_FILE)) throw new ConfigException("falta el ámbito drive.file");
        return new OAuthConfig(provider, type, id, secret, scopes);
    }

    public String scopeString() {
        StringBuilder sb = new StringBuilder();
        for (String s : scopes) { if (sb.length() > 0) sb.append(' '); sb.append(s); }
        return sb.toString();
    }

    public static final class ConfigException extends Exception { public ConfigException(String m) { super(m); } }
}
