package win.usbtv.notbrowser.oauth;

import org.json.JSONObject;

/** Tokens de una cuenta. Solo existe en memoria y cifrado por TokenVault; nunca se envía al escritorio web. */
public final class TokenSet {
    public final String accessToken, refreshToken, scope, idToken;
    public final long expiresAtMs;
    public String accountLabel;

    public TokenSet(String access, String refresh, long expiresAtMs, String scope, String idToken) {
        this.accessToken = access; this.refreshToken = refresh; this.expiresAtMs = expiresAtMs; this.scope = scope; this.idToken = idToken;
        this.accountLabel = emailFromIdToken(idToken);
    }

    public static TokenSet fromTokenResponse(JSONObject o, String previousRefresh, long nowMs) {
        String refresh = o.optString("refresh_token", null);
        if (refresh == null || refresh.isEmpty()) refresh = previousRefresh;
        long exp = nowMs + Math.max(0, o.optLong("expires_in", 3600) - 60) * 1000L; // 60 s de margen
        return new TokenSet(o.optString("access_token"), refresh, exp, o.optString("scope", ""), o.optString("id_token", null));
    }

    public boolean expired(long nowMs) { return nowMs >= expiresAtMs; }

    public boolean hasScope(String s) { return scope != null && (" " + scope + " ").contains(" " + s + " "); }

    /** Correo de la cuenta tomado del id_token recibido directamente del endpoint de tokens por TLS
     * (OpenID Connect Core 3.1.3.7: en ese caso la validación TLS sustituye a la de la firma). Solo se usa como etiqueta. */
    static String emailFromIdToken(String idToken) {
        if (idToken == null) return null;
        try {
            String[] p = idToken.split("\\.");
            if (p.length < 2) return null;
            JSONObject c = new JSONObject(new String(Pkce.Base64Url.decode(p[1]), "UTF-8"));
            String e = c.optString("email", null);
            return e != null && !e.isEmpty() ? e : null;
        } catch (Exception e) { return null; }
    }

    public String toJson() {
        try {
            JSONObject o = new JSONObject();
            o.put("access_token", accessToken); o.put("refresh_token", refreshToken); o.put("expires_at", expiresAtMs);
            o.put("scope", scope); o.put("account", accountLabel);
            return o.toString();
        } catch (Exception e) { throw new IllegalStateException(e); }
    }

    public static TokenSet fromJson(String s) {
        try {
            JSONObject o = new JSONObject(s);
            TokenSet t = new TokenSet(o.optString("access_token"), o.optString("refresh_token", null), o.optLong("expires_at"), o.optString("scope"), null);
            t.accountLabel = o.optString("account", null);
            return t;
        } catch (Exception e) { return null; }
    }
}
