package win.usbtv.notbrowser.oauth;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Registro de diagnóstico redactado (sección 143): oculta tokens, códigos, secretos y correos. */
public final class Redact {
    private static final Pattern[] P = {
            Pattern.compile("ya29\\.[A-Za-z0-9._\\-]+"),
            Pattern.compile("1//[A-Za-z0-9._\\-]+"),
            Pattern.compile("(?i)\"(access_token|refresh_token|id_token|device_code|client_secret|code|code_verifier)\"\\s*:\\s*\"[^\"]*\""),
            Pattern.compile("(?i)\\b(access_token|refresh_token|id_token|device_code|client_secret|code|code_verifier|token)=[^&\\s\"]+"),
            Pattern.compile("(?i)Bearer\\s+[A-Za-z0-9._\\-]+"),
            Pattern.compile("eyJ[A-Za-z0-9_\\-]+\\.[A-Za-z0-9_\\-]+\\.[A-Za-z0-9_\\-]+"),
    };
    private static final Pattern EMAIL = Pattern.compile("([A-Za-z0-9._%+\\-])[A-Za-z0-9._%+\\-]*@([A-Za-z0-9.\\-]+\\.[A-Za-z]{2,})");

    public static String apply(String s) {
        if (s == null) return null;
        String r = s;
        for (Pattern p : P) {
            Matcher m = p.matcher(r); StringBuffer sb = new StringBuffer();
            while (m.find()) {
                String g = m.group();
                String rep;
                if (g.startsWith("\"")) rep = g.substring(0, g.indexOf(':') + 1) + "\"[oculto]\"";
                else if (g.contains("=")) rep = g.substring(0, g.indexOf('=') + 1) + "[oculto]";
                else if (g.regionMatches(true, 0, "Bearer", 0, 6)) rep = "Bearer [oculto]";
                else rep = "[oculto]";
                m.appendReplacement(sb, Matcher.quoteReplacement(rep));
            }
            m.appendTail(sb); r = sb.toString();
        }
        return EMAIL.matcher(r).replaceAll("$1***@$2");
    }
}
