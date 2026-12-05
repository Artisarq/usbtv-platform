package win.usbtv.notbrowser.oauth;

import java.security.MessageDigest;
import java.security.SecureRandom;

/** PKCE (RFC 7636) con método S256 y valor state aleatorio. Java puro: se prueba en la JVM sin Android. */
public final class Pkce {
    private static final SecureRandom RNG = new SecureRandom();
    public final String verifier, challenge, state;

    private Pkce(String verifier, String challenge, String state) { this.verifier = verifier; this.challenge = challenge; this.state = state; }

    public static Pkce create() {
        String v = random(64);                    // 64 bytes -> 86 caracteres base64url (RFC 7636: 43 a 128)
        return new Pkce(v, s256(v), random(24));
    }

    public static String s256(String verifier) {
        try {
            byte[] d = MessageDigest.getInstance("SHA-256").digest(verifier.getBytes("US-ASCII"));
            return Base64Url.encode(d);
        } catch (Exception e) { throw new IllegalStateException("SHA-256 no disponible", e); }
    }

    static String random(int bytes) { byte[] b = new byte[bytes]; RNG.nextBytes(b); return Base64Url.encode(b); }

    /** Comparación en tiempo constante del state recibido contra el esperado. */
    public static boolean stateMatches(String expected, String got) {
        if (expected == null || got == null) return false;
        return MessageDigest.isEqual(expected.getBytes(), got.getBytes());
    }

    public static final class Base64Url {
        private static final char[] A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_".toCharArray();
        public static String encode(byte[] in) {
            StringBuilder sb = new StringBuilder((in.length * 4 + 2) / 3);
            int i = 0;
            for (; i + 2 < in.length; i += 3) {
                int n = ((in[i] & 0xff) << 16) | ((in[i + 1] & 0xff) << 8) | (in[i + 2] & 0xff);
                sb.append(A[n >>> 18]).append(A[(n >>> 12) & 63]).append(A[(n >>> 6) & 63]).append(A[n & 63]);
            }
            int rest = in.length - i;
            if (rest == 1) { int n = (in[i] & 0xff) << 16; sb.append(A[n >>> 18]).append(A[(n >>> 12) & 63]); }
            else if (rest == 2) { int n = ((in[i] & 0xff) << 16) | ((in[i + 1] & 0xff) << 8); sb.append(A[n >>> 18]).append(A[(n >>> 12) & 63]).append(A[(n >>> 6) & 63]); }
            return sb.toString();
        }
        public static byte[] decode(String s) {
            s = s.replace('-', '+').replace('_', '/');
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream();
            int buf = 0, bits = 0;
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i); int v;
                if (c >= 'A' && c <= 'Z') v = c - 'A'; else if (c >= 'a' && c <= 'z') v = c - 'a' + 26;
                else if (c >= '0' && c <= '9') v = c - '0' + 52; else if (c == '+') v = 62; else if (c == '/') v = 63; else continue;
                buf = (buf << 6) | v; bits += 6;
                if (bits >= 8) { bits -= 8; out.write((buf >> bits) & 0xff); }
            }
            return out.toByteArray();
        }
    }
}
