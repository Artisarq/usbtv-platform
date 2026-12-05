package win.usbtv.launcher;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Aviso anonimo de arranque (contador "TV recuperados" de app.usbtv.win).
 *
 * Solo se envia si el instalador dejo usbtv/registro.json con consentimiento (init.stage0 lo pasa como
 * ro.boot.usbtv_aviso_id / _token / _modelo). Se envia una vez por pendrive, la primera vez que hay internet.
 * Viajan: id y token del pendrive, version, arquitectura y las senales de hardware que permiten descartar emulacion.
 * Ninguna senal identifica a la persona (fabricante de placa, modelo de CPU, vendedores PCI).
 *
 * Un arranque en QEMU u otra maquina virtual se detecta aqui y se marca emulado=true; el sitio ademas reclasifica con
 * las mismas senales (website/lib/avisos.mjs) y nunca lo cuenta como televisor.
 */
final class AvisoArranque {
    static final String URL_AVISO = "https://app.usbtv.win/api/avisos/arranque";
    // Igual que VM_RE de website/lib/avisos.mjs
    static final String[] VM = {"qemu", "bochs", "seabios", "virtualbox", "innotek", "vmware", "kvm", "xen", "hyper-v",
            "hyperv", "parallels", "bhyve", "openstack", "google compute", "virtual machine", "linux,dummy-virt",
            "cloud hypervisor", "firecracker", "goldfish", "ranchu"};
    static final String[] PCI_VM = {"0x1af4", "0x1234", "0x15ad", "0x80ee", "0x1b36"};

    private AvisoArranque() {}

    static String leer(String ruta) {
        try {
            BufferedReader r = new BufferedReader(new FileReader(ruta));
            StringBuilder s = new StringBuilder(); String l; int n = 0;
            while ((l = r.readLine()) != null && n++ < 400) s.append(l).append('\n');
            r.close();
            return s.toString().replace('\0', ' ').trim();
        } catch (Exception e) { return ""; }
    }

    static String campoCpu(String cpuinfo, String clave) {
        for (String l : cpuinfo.split("\n")) {
            int i = l.indexOf(':');
            if (i > 0 && l.substring(0, i).trim().equalsIgnoreCase(clave)) return l.substring(i + 1).trim();
        }
        return "";
    }

    /** Senales de hardware. raiz permite probar con un arbol de archivos falso ("" en el equipo real). */
    static java.util.LinkedHashMap<String, Object> senales(String raiz) {
        java.util.LinkedHashMap<String, Object> s = new java.util.LinkedHashMap<String, Object>();
        String cpu = leer(raiz + "/proc/cpuinfo");
        String flags = campoCpu(cpu, "flags");
        s.put("hipervisor", (" " + flags + " ").contains(" hypervisor "));
        s.put("cpu_modelo", campoCpu(cpu, "model name"));
        s.put("hardware", campoCpu(cpu, "Hardware"));
        s.put("dmi_vendor", leer(raiz + "/sys/class/dmi/id/sys_vendor"));
        s.put("dmi_producto", leer(raiz + "/sys/class/dmi/id/product_name"));
        s.put("dmi_bios", leer(raiz + "/sys/class/dmi/id/bios_vendor"));
        s.put("dt_modelo", leer(raiz + "/proc/device-tree/model"));
        s.put("dt_compatible", leer(raiz + "/proc/device-tree/compatible"));
        List<String> pci = new ArrayList<String>();
        File[] devs = new File(raiz + "/sys/bus/pci/devices").listFiles();
        if (devs != null) for (File d : devs) {
            String v = leer(d.getPath() + "/vendor").toLowerCase(Locale.ROOT);
            if (v.length() > 0 && !pci.contains(v) && pci.size() < 64) pci.add(v);
        }
        s.put("pci_vendors", pci);
        return s;
    }

    /** Motivos por los que el arranque parece emulado (lista vacia = sin indicios). */
    static List<String> motivosEmulacion(java.util.Map<String, Object> s) {
        List<String> m = new ArrayList<String>();
        if (Boolean.TRUE.equals(s.get("hipervisor"))) m.add("hypervisor");
        for (String k : new String[]{"dmi_vendor", "dmi_producto", "dmi_bios", "cpu_modelo", "dt_modelo", "dt_compatible", "hardware"}) {
            String v = String.valueOf(s.get(k)).toLowerCase(Locale.ROOT);
            for (String x : VM) if (v.contains(x)) { m.add(k + ":" + x); break; }
        }
        Object p = s.get("pci_vendors");
        if (p instanceof List) for (Object v : (List<?>) p) for (String x : PCI_VM) if (x.equals(v)) m.add("pci:" + x);
        return m;
    }

    static String js(String v) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : v.toCharArray()) {
            if (c == '"' || c == '\\') b.append('\\').append(c);
            else if (c < 0x20) b.append(' ');
            else b.append(c);
        }
        return b.append('"').toString();
    }

    static String cuerpo(String id, String token, String version, String arquitectura, String abi, java.util.Map<String, Object> s) {
        StringBuilder b = new StringBuilder("{");
        b.append("\"id\":").append(js(id)).append(",\"token\":").append(js(token))
         .append(",\"version_os\":").append(js(version)).append(",\"arquitectura\":").append(js(arquitectura))
         .append(",\"emulado\":").append(!motivosEmulacion(s).isEmpty()).append(",\"senales\":{\"abi\":").append(js(abi));
        for (java.util.Map.Entry<String, Object> e : s.entrySet()) {
            b.append(',').append(js(e.getKey())).append(':');
            Object v = e.getValue();
            if (v instanceof Boolean) b.append(v);
            else if (v instanceof List) {
                b.append('['); int i = 0;
                for (Object x : (List<?>) v) { if (i++ > 0) b.append(','); b.append(js(String.valueOf(x))); }
                b.append(']');
            } else { String t = String.valueOf(v); b.append(js(t.length() > 120 ? t.substring(0, 120) : t)); }
        }
        return b.append("}}").toString();
    }

    /** POST del aviso. Devuelve el codigo HTTP o -1 sin red. 200/201 = registrado; 404 = pendrive no registrado. */
    static int enviar(String cuerpo) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(URL_AVISO).openConnection();
            c.setConnectTimeout(8000); c.setReadTimeout(8000); c.setDoOutput(true); c.setRequestMethod("POST");
            c.setRequestProperty("content-type", "application/json"); c.setRequestProperty("user-agent", "USBTV-OS");
            OutputStream o = c.getOutputStream(); o.write(cuerpo.getBytes("UTF-8")); o.close();
            int code = c.getResponseCode(); c.disconnect();
            return code;
        } catch (Exception e) { return -1; }
    }

    static boolean idValido(String id, String token) {
        return id.matches("[0-9a-f]{32}") && token.matches("[0-9a-f]{32,64}");
    }

    /** Main de prueba en la JVM de escritorio: java AvisoArranque <raiz-falsa> imprime el cuerpo sin enviarlo. */
    public static void main(String[] a) {
        java.util.Map<String, Object> s = senales(a.length > 0 ? a[0] : "");
        System.out.println(cuerpo("0123456789abcdef0123456789abcdef", "abababababababababababababababababababababababababababababababab", "1.0.0-alpha.1",
                System.getProperty("os.arch"), "-", s));
        System.out.println("motivos_emulacion=" + motivosEmulacion(s));
    }
}
