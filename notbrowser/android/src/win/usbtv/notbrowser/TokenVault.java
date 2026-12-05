package win.usbtv.notbrowser;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;

import java.security.KeyStore;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

import org.json.JSONObject;

import win.usbtv.notbrowser.oauth.TokenSet;

/** Tokens de MI PC cifrados con una clave AES-256-GCM del almacén de claves de Android (sección 140).
 * La clave no sale del Keystore. En la base exportable solo queda oauth_connection con secure_token_ref.
 * Si el Keystore no funciona en el equipo, los tokens se mantienen solo en memoria durante la sesión y se avisa. */
final class TokenVault {
    static final String ALIAS = "notbrowser-oauth-v1", REF = "androidkeystore:" + ALIAS;
    final SharedPreferences vault, conn;
    TokenSet memoryOnly; boolean keystoreOk = true; String keystoreError;

    TokenVault(Context c) {
        vault = c.getSharedPreferences("nb-vault", Context.MODE_PRIVATE);
        conn = c.getSharedPreferences("nb-oauth-connection", Context.MODE_PRIVATE);
    }

    private SecretKey key() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore"); ks.load(null);
        if (!ks.containsAlias(ALIAS)) {
            KeyGenerator kg = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
            kg.init(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .setKeySize(256).build());
            return kg.generateKey();
        }
        return (SecretKey) ks.getKey(ALIAS, null);
    }

    synchronized void save(TokenSet t) {
        try {
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding"); c.init(Cipher.ENCRYPT_MODE, key());
            byte[] ct = c.doFinal(t.toJson().getBytes("UTF-8"));
            vault.edit().putString("iv", Base64.encodeToString(c.getIV(), Base64.NO_WRAP)).putString("ct", Base64.encodeToString(ct, Base64.NO_WRAP)).commit();
            keystoreOk = true; memoryOnly = null;
        } catch (Exception e) {
            keystoreOk = false; keystoreError = e.getClass().getSimpleName(); memoryOnly = t;
            vault.edit().clear().commit();
        }
        saveConnection(t, "conectada");
    }

    synchronized TokenSet load() {
        if (memoryOnly != null) return memoryOnly;
        String iv = vault.getString("iv", null), ct = vault.getString("ct", null);
        if (iv == null || ct == null) return null;
        try {
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.DECRYPT_MODE, key(), new GCMParameterSpec(128, Base64.decode(iv, Base64.NO_WRAP)));
            return TokenSet.fromJson(new String(c.doFinal(Base64.decode(ct, Base64.NO_WRAP)), "UTF-8"));
        } catch (Exception e) { keystoreError = e.getClass().getSimpleName(); clear(); return null; }
    }

    synchronized void clear() {
        memoryOnly = null;
        vault.edit().clear().commit();
        try { KeyStore ks = KeyStore.getInstance("AndroidKeyStore"); ks.load(null); if (ks.containsAlias(ALIAS)) ks.deleteEntry(ALIAS); } catch (Exception ignored) {}
        conn.edit().putString("status", "desconectada").remove("account_label").commit();
    }

    /** oauth_connection(id, provider, account_label, scopes, status, secure_token_ref) — sin tokens. */
    void saveConnection(TokenSet t, String status) {
        conn.edit().putString("id", "google-1").putString("provider", "google").putString("account_label", t.accountLabel)
                .putString("scopes", t.scope).putString("status", status)
                .putString("secure_token_ref", keystoreOk ? REF : "memoria:sesion").commit();
    }

    JSONObject connectionJson() {
        JSONObject o = new JSONObject();
        try {
            o.put("id", conn.getString("id", null)); o.put("provider", conn.getString("provider", "google"));
            o.put("account_label", conn.getString("account_label", null)); o.put("scopes", conn.getString("scopes", null));
            o.put("status", conn.getString("status", "desconectada")); o.put("secure_token_ref", conn.getString("secure_token_ref", null));
        } catch (Exception ignored) {}
        return o;
    }
}
