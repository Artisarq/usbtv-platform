package win.usbtv.launcher;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.List;

/** Subtitulos SRT (UTF-8). Se buscan junto al video con el mismo nombre: pelicula.mp4 -> pelicula.srt / pelicula.es.srt. */
public final class Srt {
    public static final class Cue { public int start, end; public String text; }
    public final List<Cue> cues = new ArrayList<Cue>();
    public final String file;

    private Srt(String file) { this.file = file; }

    static int ms(String t) {
        // 00:01:02,345
        String[] a = t.trim().replace('.', ',').split("[:,]");
        return ((Integer.parseInt(a[0]) * 60 + Integer.parseInt(a[1])) * 60 + Integer.parseInt(a[2])) * 1000 + Integer.parseInt(a[3]);
    }

    public static Srt parse(File f) {
        Srt s = new Srt(f.getName());
        try {
            BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f), "UTF-8"));
            String l; Cue cur = null; StringBuilder txt = new StringBuilder();
            while ((l = r.readLine()) != null) {
                l = l.replace("﻿", "");
                if (l.contains("-->")) {
                    String[] p = l.split("-->");
                    cur = new Cue(); cur.start = ms(p[0]); cur.end = ms(p[1].trim().split(" ")[0]); txt.setLength(0);
                } else if (l.trim().length() == 0) {
                    if (cur != null) { cur.text = txt.toString().replaceAll("<[^>]+>", ""); s.cues.add(cur); cur = null; }
                } else if (cur != null) {
                    if (txt.length() > 0) txt.append('\n');
                    txt.append(l);
                }
            }
            if (cur != null) { cur.text = txt.toString().replaceAll("<[^>]+>", ""); s.cues.add(cur); }
            r.close();
        } catch (Exception e) { /* archivo ilegible: sin subtitulos */ }
        return s;
    }

    /** Busca un .srt con el mismo nombre base que el video. */
    public static Srt find(File video) {
        String n = video.getName(); int d = n.lastIndexOf('.'); String base = d > 0 ? n.substring(0, d) : n;
        File dir = video.getParentFile(); if (dir == null) return null;
        String[] cand = {base + ".srt", base + ".es.srt", base + ".spa.srt"};
        for (String c : cand) { File f = new File(dir, c); if (f.isFile()) { Srt s = parse(f); return s.cues.isEmpty() ? null : s; } }
        return null;
    }

    public String at(int pos) {
        for (Cue c : cues) if (pos >= c.start && pos <= c.end) return c.text;
        return "";
    }
}
