package win.usbtv.launcher;

import java.math.BigInteger;
import java.security.MessageDigest;

/** Verificacion de firmas Ed25519 (RFC 8032, seccion 5.1.7) con BigInteger. Solo verifica; no firma.
 *  Es lenta (decenas de ms) pero se usa una vez por actualizacion de listas. */
public final class Ed25519 {
    private static final BigInteger P = BigInteger.ONE.shiftLeft(255).subtract(BigInteger.valueOf(19));
    private static final BigInteger Q = BigInteger.ONE.shiftLeft(252).add(new BigInteger("27742317777372353535851937790883648493"));
    private static final BigInteger D = BigInteger.valueOf(-121665).multiply(inv(BigInteger.valueOf(121666))).mod(P);
    private static final BigInteger D2 = D.shiftLeft(1).mod(P);
    private static final BigInteger SQRT_M1 = BigInteger.valueOf(2).modPow(P.subtract(BigInteger.ONE).shiftRight(2), P);
    private static final BigInteger[] G;
    static {
        BigInteger gy = BigInteger.valueOf(4).multiply(inv(BigInteger.valueOf(5))).mod(P);
        BigInteger gx = recoverX(gy, 0);
        G = new BigInteger[]{gx, gy, BigInteger.ONE, gx.multiply(gy).mod(P)};
    }
    private Ed25519() {}

    private static BigInteger inv(BigInteger x) { return x.modPow(P.subtract(BigInteger.valueOf(2)), P); }

    private static BigInteger recoverX(BigInteger y, int sign) {
        if (y.compareTo(P) >= 0) return null;
        BigInteger y2 = y.multiply(y);
        BigInteger x2 = y2.subtract(BigInteger.ONE).multiply(inv(D.multiply(y2).add(BigInteger.ONE))).mod(P);
        if (x2.signum() == 0) return sign == 1 ? null : BigInteger.ZERO;
        BigInteger x = x2.modPow(P.add(BigInteger.valueOf(3)).shiftRight(3), P);
        if (x.multiply(x).subtract(x2).mod(P).signum() != 0) x = x.multiply(SQRT_M1).mod(P);
        if (x.multiply(x).subtract(x2).mod(P).signum() != 0) return null;
        if (x.testBit(0) != (sign == 1)) x = P.subtract(x);
        return x;
    }

    private static BigInteger[] add(BigInteger[] a, BigInteger[] b) {
        BigInteger A = a[1].subtract(a[0]).multiply(b[1].subtract(b[0])).mod(P);
        BigInteger B = a[1].add(a[0]).multiply(b[1].add(b[0])).mod(P);
        BigInteger C = a[3].multiply(D2).multiply(b[3]).mod(P);
        BigInteger Dd = a[2].shiftLeft(1).multiply(b[2]).mod(P);
        BigInteger E = B.subtract(A), F = Dd.subtract(C), Gg = Dd.add(C), H = B.add(A);
        return new BigInteger[]{E.multiply(F).mod(P), Gg.multiply(H).mod(P), F.multiply(Gg).mod(P), E.multiply(H).mod(P)};
    }

    private static BigInteger[] mul(BigInteger s, BigInteger[] p) {
        BigInteger[] q = {BigInteger.ZERO, BigInteger.ONE, BigInteger.ONE, BigInteger.ZERO};
        for (int i = 0; i < s.bitLength(); i++) {
            if (s.testBit(i)) q = add(q, p);
            p = add(p, p);
        }
        return q;
    }

    private static boolean equal(BigInteger[] a, BigInteger[] b) {
        return a[0].multiply(b[2]).subtract(b[0].multiply(a[2])).mod(P).signum() == 0
            && a[1].multiply(b[2]).subtract(b[1].multiply(a[2])).mod(P).signum() == 0;
    }

    private static BigInteger le(byte[] b, int off, int len) {
        byte[] r = new byte[len];
        for (int i = 0; i < len; i++) r[i] = b[off + len - 1 - i];
        return new BigInteger(1, r);
    }

    private static BigInteger[] decompress(byte[] s, int off) {
        BigInteger y = le(s, off, 32);
        int sign = y.testBit(255) ? 1 : 0;
        y = y.clearBit(255);
        BigInteger x = recoverX(y, sign);
        if (x == null) return null;
        return new BigInteger[]{x, y, BigInteger.ONE, x.multiply(y).mod(P)};
    }

    public static boolean verify(byte[] pub, byte[] msg, byte[] sig) {
        try {
            if (pub == null || sig == null || pub.length != 32 || sig.length != 64) return false;
            BigInteger[] A = decompress(pub, 0);
            if (A == null) return false;
            BigInteger[] R = decompress(sig, 0);
            if (R == null) return false;
            BigInteger s = le(sig, 32, 32);
            if (s.compareTo(Q) >= 0) return false;
            MessageDigest md = MessageDigest.getInstance("SHA-512");
            md.update(sig, 0, 32); md.update(pub); md.update(msg);
            BigInteger h = le(md.digest(), 0, 64).mod(Q);
            return equal(mul(s, G), add(R, mul(h, A)));
        } catch (Exception e) {
            return false;
        }
    }
}
