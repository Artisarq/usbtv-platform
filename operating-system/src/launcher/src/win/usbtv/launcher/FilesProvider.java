package win.usbtv.launcher;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;

/**
 * Entrega archivos del explorador a otras apps (por ejemplo, el instalador de paquetes de Android 12, que ya
 * no acepta rutas file://). Solo lectura y solo bajo las raices del explorador; el acceso se concede por URI
 * (FLAG_GRANT_READ_URI_PERMISSION) porque el proveedor no esta exportado.
 * URI: content://win.usbtv.launcher.files/ruta/absoluta
 */
public class FilesProvider extends ContentProvider {
    public static final String AUTH = "win.usbtv.launcher.files";
    static final String[] ROOTS = {"/usbtv/media/", "/sdcard/", "/storage/", "/mnt/media_rw/"};

    public static Uri uri(File f) { return Uri.parse("content://" + AUTH + Uri.encode(f.getAbsolutePath(), "/")); }

    static File file(Uri u) throws FileNotFoundException {
        File f = new File(u.getPath());
        try {
            String c = f.getCanonicalPath();
            for (String r : ROOTS) if (c.startsWith(r)) return f;
        } catch (Exception e) { /* ruta invalida */ }
        throw new FileNotFoundException("fuera de las carpetas permitidas: " + u.getPath());
    }

    @Override public boolean onCreate() { return true; }

    @Override public String getType(Uri u) {
        String n = u.getPath() == null ? "" : u.getPath().toLowerCase(java.util.Locale.ROOT);
        if (n.endsWith(".apk")) return "application/vnd.android.package-archive";
        String e = n.lastIndexOf('.') < 0 ? "" : n.substring(n.lastIndexOf('.') + 1);
        String t = android.webkit.MimeTypeMap.getSingleton().getMimeTypeFromExtension(e);
        return t == null ? "application/octet-stream" : t;
    }

    @Override public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        if (!"r".equals(mode)) throw new FileNotFoundException("solo lectura");
        return ParcelFileDescriptor.open(file(u), ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override public Cursor query(Uri u, String[] proj, String sel, String[] args, String order) {
        try {
            File f = file(u);
            MatrixCursor c = new MatrixCursor(new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE});
            c.addRow(new Object[]{f.getName(), f.length()});
            return c;
        } catch (FileNotFoundException e) { return null; }
    }

    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
