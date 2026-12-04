package win.usbtv.launcher;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

/** Lector M3U/M3U8 extendido (#EXTINF con atributos tvg-*, group-title). Elimina URL duplicadas. */
public final class M3U {
    public static final class Channel {
        public String name, url, group, list, country;
        public boolean unavailable, favorite;
        public String toString() { return (favorite ? "* " : "") + (unavailable ? "[no disponible] " : "") + name + (group != null && group.length() > 0 ? "  ·  " + group : ""); }
    }

    static String attr(String line, String key) {
        int i = line.indexOf(key + "=\"");
        if (i < 0) return null;
        int j = line.indexOf('"', i + key.length() + 2);
        return j < 0 ? null : line.substring(i + key.length() + 2, j);
    }

    public static List<Channel> parse(String text, String list) {
        List<Channel> out = new ArrayList<Channel>();
        HashSet<String> seen = new HashSet<String>();
        String[] lines = text.replace("\r", "").split("\n");
        if (lines.length == 0 || !lines[0].trim().startsWith("#EXTM3U")) return out;
        Channel cur = null;
        for (String raw : lines) {
            String l = raw.trim();
            if (l.startsWith("#EXTINF")) {
                cur = new Channel();
                int c = l.lastIndexOf(',');
                cur.name = c >= 0 ? l.substring(c + 1).trim() : "Canal";
                cur.group = attr(l, "group-title");
                cur.country = attr(l, "tvg-country");
                cur.list = list;
            } else if (l.length() > 0 && !l.startsWith("#")) {
                if (cur == null) { cur = new Channel(); cur.name = l; cur.list = list; }
                boolean ok = l.startsWith("http://") || l.startsWith("https://");
                if (ok && seen.add(l)) { cur.url = l; out.add(cur); }
                cur = null;
            }
        }
        return out;
    }
}
