package win.usbtv.notbrowser.oauth;

/** Direcciones oficiales de Google (developers.google.com/identity/protocols/oauth2/limited-input-device y native-app).
 * Las pruebas en la JVM usan un servidor local simulado; la app siempre usa GOOGLE. */
public final class Endpoints {
    public final String deviceCode, authorize, token, revoke, userinfo, driveFiles;

    public Endpoints(String deviceCode, String authorize, String token, String revoke, String userinfo, String driveFiles) {
        this.deviceCode = deviceCode; this.authorize = authorize; this.token = token; this.revoke = revoke; this.userinfo = userinfo; this.driveFiles = driveFiles;
    }

    public static final Endpoints GOOGLE = new Endpoints(
            "https://oauth2.googleapis.com/device/code",
            "https://accounts.google.com/o/oauth2/v2/auth",
            "https://oauth2.googleapis.com/token",
            "https://oauth2.googleapis.com/revoke",
            "https://openidconnect.googleapis.com/v1/userinfo",
            "https://www.googleapis.com/drive/v3/files");

    public static Endpoints local(String base) {
        return new Endpoints(base + "/device/code", base + "/auth", base + "/token", base + "/revoke", base + "/userinfo", base + "/drive/v3/files");
    }
}
