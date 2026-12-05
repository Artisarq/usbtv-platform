package win.usbtv.notbrowser.oauth;

import org.json.JSONArray;
import org.json.JSONObject;

/** Cliente mínimo de Google Drive API v3 (D67). Con drive.file solo ve archivos creados o abiertos con esta app. */
public final class DriveApi {
    public static final int MAX_PREVIEW = 2 * 1024 * 1024;
    final Endpoints ep;
    public DriveApi(Endpoints ep) { this.ep = ep; }

    public static final class ApiError extends Exception { public final int status; public ApiError(int s, String m) { super(m); status = s; } }

    /** Literal de cadena para el parámetro q de Drive: escapa \ y ' (developers.google.com/drive/api/guides/search-files). */
    public static String quote(String s) { return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"; }

    public static String buildQuery(String text) {
        String base = "trashed = false";
        if (text == null || text.trim().isEmpty()) return base;
        return "name contains " + quote(text.trim()) + " and " + base;
    }

    public JSONObject list(String token, String text, String pageToken) throws Exception {
        String url = ep.driveFiles + "?" + Http.form(Http.params("q", buildQuery(text), "pageSize", "50", "spaces", "drive",
                "orderBy", "modifiedTime desc", "fields", "nextPageToken,files(id,name,mimeType,modifiedTime,size,webViewLink)",
                "pageToken", pageToken == null || pageToken.isEmpty() ? null : pageToken));
        Http.Response r = Http.get(url, token, 4 << 20);
        if (r.status != 200) throw new ApiError(r.status, "Drive respondió " + r.status);
        return new JSONObject(r.text());
    }

    public JSONObject meta(String token, String id) throws Exception {
        if (!id.matches("[A-Za-z0-9_\\-]{5,200}")) throw new ApiError(400, "identificador no válido");
        Http.Response r = Http.get(ep.driveFiles + "/" + id + "?fields=id,name,mimeType,size,webViewLink", token, 65536);
        if (r.status != 200) throw new ApiError(r.status, "Drive respondió " + r.status);
        return new JSONObject(r.text());
    }

    public byte[] content(String token, String id) throws Exception {
        Http.Response r = Http.get(ep.driveFiles + "/" + id + "?alt=media", token, MAX_PREVIEW);
        if (r.status != 200) throw new ApiError(r.status, "Drive respondió " + r.status);
        return r.body;
    }

    public static JSONArray files(JSONObject listResponse) { JSONArray a = listResponse.optJSONArray("files"); return a == null ? new JSONArray() : a; }
}
