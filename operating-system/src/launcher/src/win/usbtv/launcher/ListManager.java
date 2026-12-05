package win.usbtv.launcher;

import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Cliente de listas USBTV. Solo consulta la base configurada (por defecto https://usbtv.win/listas/).
 * Protocolo: index.json (formato 2 de tools/guardian_to_listas.py: "serial" y "listas"[{archivo, sha256}])
 * + index.json.sig (firma Ed25519 en base64 de los bytes exactos de index.json).
 * Guarda en cache la ultima version valida de cada archivo y la usa si la red, la firma o el hash fallan.
 * Rechaza un index.json con "serial" menor que el ya aceptado (proteccion contra listas viejas repetidas).
 */
public final class ListManager {
    public static final String DEFAULT_BASE = "https://usbtv.win/listas/";
    public static final String[] LISTS = {"chile", "latinoamerica", "internacional", "noticias", "cultura", "educacion"};

    public static final class Result {
        public final Map<String, String> state = new LinkedHashMap<String, String>();
        public final Map<String, List<M3U.Channel>> channels = new LinkedHashMap<String, List<M3U.Channel>>();
        public String indexState = "";
        public long serial = -1;
    }

    private final File dir;
    private final String base;
    private final byte[][] pubkeys;

    public ListManager(File cacheDir, String base, String[] pubkeysB64) {
        this.dir = new File(cacheDir, "listas");
        this.dir.mkdirs();
        this.base = base.endsWith("/") ? base : base + "/";
        this.pubkeys = new byte[pubkeysB64.length][];
        for (int i = 0; i < pubkeysB64.length; i++) pubkeys[i] = Base64.decode(pubkeysB64[i], Base64.DEFAULT);
    }

    public String base() { return base; }

    static byte[] get(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(8000); c.setReadTimeout(15000);
        c.setRequestProperty("User-Agent", "USBTV-OS/0.4");
        try {
            if (c.getResponseCode() != 200) throw new Exception("HTTP " + c.getResponseCode());
            InputStream in = c.getInputStream();
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[16384]; int n; long tot = 0;
            while ((n = in.read(b)) > 0) { o.write(b, 0, n); tot += n; if (tot > 8 << 20) throw new Exception("archivo demasiado grande"); }
            return o.toByteArray();
        } finally { c.disconnect(); }
    }

    static String sha256(byte[] d) throws Exception {
        byte[] h = MessageDigest.getInstance("SHA-256").digest(d);
        StringBuilder s = new StringBuilder();
        for (byte x : h) s.append(String.format("%02x", x & 0xff));
        return s.toString();
    }

    private byte[] read(String name) {
        try {
            File f = new File(dir, name);
            if (!f.exists()) return null;
            FileInputStream in = new FileInputStream(f);
            byte[] b = new byte[(int) f.length()]; int off = 0, n;
            while (off < b.length && (n = in.read(b, off, b.length - off)) > 0) off += n;
            in.close(); return b;
        } catch (Exception e) { return null; }
    }

    private void writeAtomic(String name, byte[] data) throws Exception {
        File tmp = new File(dir, name + ".tmp");
        FileOutputStream o = new FileOutputStream(tmp); o.write(data); o.getFD().sync(); o.close();
        if (!tmp.renameTo(new File(dir, name))) throw new Exception("no se pudo guardar " + name);
    }

    private boolean sigOk(byte[] idx, byte[] sigB64) {
        try {
            byte[] sig = Base64.decode(new String(sigB64, "UTF-8").trim(), Base64.DEFAULT);
            for (byte[] k : pubkeys) if (Ed25519.verify(k, idx, sig)) return true;
        } catch (Exception e) { /* firma ilegible */ }
        return false;
    }

    /** Actualiza las listas (llamar fuera del hilo de la interfaz). */
    public Result refresh() {
        Result r = new Result();
        byte[] cachedIdx = read("index.json");
        long cachedSerial = -1;
        try { if (cachedIdx != null) cachedSerial = new JSONObject(new String(cachedIdx, "UTF-8")).optLong("serial", -1); } catch (Exception e) { cachedIdx = null; }
        JSONObject idx = null;
        try {
            byte[] raw = get(base + "index.json");
            byte[] sig = get(base + "index.json.sig");
            if (!sigOk(raw, sig)) {
                r.indexState = "firma invalida: se usa la ultima lista valida";
            } else {
                JSONObject j = new JSONObject(new String(raw, "UTF-8"));
                long serial = j.optLong("serial", -1);
                if (serial < cachedSerial) {
                    r.indexState = "indice mas antiguo (serial " + serial + " < " + cachedSerial + "): rechazado";
                } else {
                    idx = j;
                    writeAtomic("index.json", raw);
                    r.indexState = serial == cachedSerial ? "verificado, sin cambios" : "verificado, nuevo (serial " + serial + ")";
                }
            }
        } catch (Exception e) {
            r.indexState = "sin conexion (" + e.getMessage() + "): se usa la cache";
        }
        if (idx == null && cachedIdx != null) {
            try { idx = new JSONObject(new String(cachedIdx, "UTF-8")); } catch (Exception e) { idx = null; }
        }
        r.serial = idx == null ? -1 : idx.optLong("serial", -1);
        JSONArray lists = idx == null ? null : idx.optJSONArray("listas");
        for (String name : LISTS) {
            String file = name + ".m3u";
            byte[] cached = read(file);
            String st;
            try {
                JSONObject meta = find(lists, file);
                if (meta == null) {
                    st = cached != null ? "respaldo (no esta en el indice)" : "sin datos";
                } else {
                    String want = meta.getString("sha256");
                    if (cached != null && sha256(cached).equals(want)) {
                        st = "sin cambios";
                    } else {
                        byte[] d = get(base + file);
                        if (!sha256(d).equals(want)) {
                            st = cached != null ? "hash distinto: respaldo de la ultima valida" : "hash distinto: descartada";
                        } else {
                            writeAtomic(file, d); cached = d;
                            st = cachedSerialStr(cachedSerial) + "actualizada";
                        }
                    }
                }
            } catch (Exception e) {
                st = (cached != null ? "respaldo" : "sin datos") + " (" + e.getMessage() + ")";
            }
            r.state.put(name, st);
            List<M3U.Channel> ch = new ArrayList<M3U.Channel>();
            if (cached != null) { try { ch = M3U.parse(new String(cached, "UTF-8"), name); } catch (Exception e) { /* lista ilegible */ } }
            r.channels.put(name, ch);
        }
        return r;
    }

    private static JSONObject find(JSONArray a, String file) {
        if (a == null) return null;
        for (int i = 0; i < a.length(); i++) { JSONObject o = a.optJSONObject(i); if (o != null && file.equals(o.optString("archivo"))) return o; }
        return null;
    }

    private static String cachedSerialStr(long s) { return s < 0 ? "" : "modificada y "; }
}
