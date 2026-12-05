package win.usbtv.notbrowser.oauth;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.util.LinkedHashMap;
import java.util.Map;

/** HTTP mínimo con HttpURLConnection (disponible en Android y en la JVM). Nunca registra cuerpos ni cabeceras. */
public final class Http {
    public static final class Response {
        public final int status; public final byte[] body; public final String contentType;
        Response(int s, byte[] b, String ct) { status = s; body = b; contentType = ct; }
        public String text() { try { return new String(body, "UTF-8"); } catch (Exception e) { return ""; } }
    }

    public static int connectTimeoutMs = 15000, readTimeoutMs = 30000;

    public static String form(Map<String, String> m) {
        StringBuilder sb = new StringBuilder();
        try {
            for (Map.Entry<String, String> e : m.entrySet()) {
                if (e.getValue() == null) continue;
                if (sb.length() > 0) sb.append('&');
                sb.append(URLEncoder.encode(e.getKey(), "UTF-8")).append('=').append(URLEncoder.encode(e.getValue(), "UTF-8"));
            }
        } catch (Exception e) { throw new IllegalStateException(e); }
        return sb.toString();
    }

    public static Map<String, String> params(String... kv) {
        Map<String, String> m = new LinkedHashMap<String, String>();
        for (int i = 0; i + 1 < kv.length; i += 2) m.put(kv[i], kv[i + 1]);
        return m;
    }

    public static Response postForm(String url, Map<String, String> fields) throws java.io.IOException {
        HttpURLConnection c = open(url, null);
        c.setRequestMethod("POST"); c.setDoOutput(true);
        c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
        byte[] b = form(fields).getBytes("UTF-8");
        OutputStream o = c.getOutputStream(); o.write(b); o.close();
        return read(c, 1 << 20);
    }

    public static Response get(String url, String bearer, int maxBytes) throws java.io.IOException {
        HttpURLConnection c = open(url, bearer);
        return read(c, maxBytes);
    }

    static HttpURLConnection open(String url, String bearer) throws java.io.IOException {
        URL u = new URL(url);
        if (!"https".equals(u.getProtocol()) && !"127.0.0.1".equals(u.getHost()) && !"localhost".equals(u.getHost()))
            throw new java.io.IOException("se exige HTTPS para " + u.getHost());
        HttpURLConnection c = (HttpURLConnection) u.openConnection();
        c.setConnectTimeout(connectTimeoutMs); c.setReadTimeout(readTimeoutMs); c.setUseCaches(false);
        c.setInstanceFollowRedirects(false);
        c.setRequestProperty("Accept", "application/json");
        if (bearer != null) c.setRequestProperty("Authorization", "Bearer " + bearer);
        return c;
    }

    static Response read(HttpURLConnection c, int maxBytes) throws java.io.IOException {
        int s = c.getResponseCode();
        InputStream in = s >= 400 ? c.getErrorStream() : c.getInputStream();
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        if (in != null) {
            byte[] buf = new byte[8192]; int n;
            while ((n = in.read(buf)) > 0) { out.write(buf, 0, n); if (out.size() > maxBytes) { in.close(); throw new java.io.IOException("respuesta mayor que el límite de " + maxBytes + " bytes"); } }
            in.close();
        }
        String ct = c.getContentType();
        c.disconnect();
        return new Response(s, out.toByteArray(), ct);
    }
}
