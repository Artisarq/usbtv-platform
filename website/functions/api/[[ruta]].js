// API publica de usbtv.win (Cloudflare Pages Functions + D1). Solo lectura salvo POST /api/reportes y los avisos
// anonimos POST /api/avisos/preparado y /api/avisos/arranque (ver website/lib/avisos.mjs y DECISIONS.md).
import { validarPreparado, validarArranque, LIMITE_DIA } from '../../lib/avisos.mjs';
// Todos los datos salen de D1; si una tabla esta vacia se devuelve vacia (nunca datos de relleno).
const JSONH = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: JSONH });
const err = (status, msg) => json({ error: msg }, status);
const lim = (v, d = 50, max = 200) => Math.max(1, Math.min(max, parseInt(v || d, 10) || d));

async function sha256hex(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
}

// Lee un cuerpo JSON pequeno; devuelve {b} o {r: Response de error}.
async function cuerpoJSON(req, max) {
  if ((req.headers.get('content-type') || '').split(';')[0] !== 'application/json') return { r: err(415, 'se espera JSON') };
  const raw = await req.text();
  if (raw.length > max) return { r: err(413, 'demasiado grande') };
  try { return { b: JSON.parse(raw) }; } catch { return { r: err(400, 'JSON invalido') }; }
}

// Limite por origen y dia sin guardar la IP: clave = SHA-256(IP|dia|tipo|sal). Borra las filas de dias anteriores.
async function limiteDiario(db, req, env, tipo) {
  const dia = new Date().toISOString().slice(0, 10);
  const clave = await sha256hex(`${req.headers.get('cf-connecting-ip') || '0'}|${dia}|${tipo}|${env.REPORT_SALT || 'usbtv'}`);
  await db.prepare('DELETE FROM avisos_limite WHERE dia < ?').bind(dia).run();
  const f = await db.prepare(`INSERT INTO avisos_limite (clave, dia, n) VALUES (?, ?, 1)
    ON CONFLICT(clave) DO UPDATE SET n = n + 1 RETURNING n`).bind(clave, dia).first();
  return f.n > LIMITE_DIA[tipo];
}

const NIVELES = ['fisica_verificada', 'documentada', 'experimental', 'parcial', 'mecanismo_no_identificado', 'investigacion_insuficiente', 'incompatible_restricciones'];

const rutas = {
  async 'GET estado'(db) {
    const one = async (sql, ...p) => (await db.prepare(sql).bind(...p).first()) || {};
    const c = async t => (await one(`SELECT COUNT(*) n FROM ${t}`)).n;
    const niveles = {};
    for (const r of (await db.prepare('SELECT compatibility_level k, COUNT(*) n FROM television_models GROUP BY 1').all()).results) niveles[r.k] = r.n;
    const canales = {};
    for (const r of (await db.prepare('SELECT status k, COUNT(*) n FROM channels GROUP BY 1').all()).results) canales[r.k] = r.n;
    const agentes = (await db.prepare(`SELECT agent, MAX(started) ultima, status FROM agent_runs GROUP BY agent`).all()).results;
    return {
      fabricantes: await c('manufacturers'), modelos: await c('television_models'), modelos_exactos: (await one('SELECT COUNT(*) n FROM television_models WHERE is_family=0')).n,
      firmware: await c('firmware_versions'), plataformas: await c('chipsets'), adaptadores: await c('platform_adapters'),
      niveles, canales, agentes, versiones: await c('releases'), reportes_usuarios: await c('tv_reports'),
      incidentes_abiertos: (await one(`SELECT COUNT(*) n FROM system_incidents WHERE status='abierto'`)).n,
      pruebas: (await db.prepare('SELECT kind, result, COUNT(*) n FROM test_runs GROUP BY 1,2').all()).results,
      nota: 'Las pruebas emuladas o simuladas no son pruebas en televisor real.'
    };
  },
  async 'GET modelos'(db, u) {
    const q = u.searchParams, w = [], p = [];
    const add = (cond, v) => { if (v) { w.push(cond); p.push(v); } };
    add('m.name LIKE ?', q.get('fabricante') && `%${q.get('fabricante')}%`);
    add('t.model LIKE ?', q.get('modelo') && `%${q.get('modelo')}%`);
    if (q.get('anio')) { w.push('(t.year_from IS NULL OR t.year_from <= ?) AND (t.year_to IS NULL OR t.year_to >= ?)'); p.push(+q.get('anio'), +q.get('anio')); }
    if (q.get('procesador')) { w.push('(c.vendor LIKE ? OR c.model LIKE ? OR c.family LIKE ?)'); const v = `%${q.get('procesador')}%`; p.push(v, v, v); }
    add('t.architecture = ?', q.get('arquitectura'));
    add('b.code LIKE ?', q.get('placa') && `%${q.get('placa')}%`);
    if (q.get('firmware')) { w.push('EXISTS (SELECT 1 FROM firmware_versions f WHERE f.model_id=t.id AND f.version LIKE ?)'); p.push(`%${q.get('firmware')}%`); }
    if (q.get('nivel')) { if (!NIVELES.includes(q.get('nivel'))) return err(400, 'nivel invalido'); w.push('t.compatibility_level = ?'); p.push(q.get('nivel')); }
    const sql = `SELECT t.*, m.name manufacturer, c.vendor chip_vendor, c.model chip_model, b.code board
      FROM television_models t JOIN manufacturers m ON m.id=t.manufacturer_id LEFT JOIN chipsets c ON c.id=t.chipset_id
      LEFT JOIN board_revisions b ON b.id=t.board_revision_id ${w.length ? 'WHERE ' + w.join(' AND ') : ''}
      ORDER BY m.name, t.model LIMIT ${lim(q.get('limite'))}`;
    return { modelos: (await db.prepare(sql).bind(...p).all()).results };
  },
  async 'GET modelo'(db, u, id) {
    const t = await db.prepare('SELECT * FROM television_models WHERE id=?').bind(id).first();
    if (!t) return err(404, 'no existe');
    const ev = (await db.prepare('SELECT evidence_kind, result, claim, url, recorded FROM compatibility_results WHERE model_id=? ORDER BY recorded DESC').bind(id).all()).results;
    const fw = (await db.prepare('SELECT * FROM firmware_versions WHERE model_id=?').bind(id).all()).results;
    return { modelo: t, evidencias: ev, firmware: fw };
  },
  async 'GET firmware'(db, u) {
    return { firmware: (await db.prepare(`SELECT f.*, t.model, m.name manufacturer, l.name license, l.redistribution
      FROM firmware_versions f LEFT JOIN television_models t ON t.id=f.model_id LEFT JOIN manufacturers m ON m.id=t.manufacturer_id
      LEFT JOIN firmware_licenses l ON l.id=f.license_id ORDER BY m.name, t.model LIMIT ${lim(u.searchParams.get('limite'))}`).all()).results };
  },
  async 'GET canales'(db, u) {
    const q = u.searchParams, w = [], p = [];
    if (q.get('pais')) { w.push('c.country=?'); p.push(q.get('pais')); }
    if (q.get('categoria')) { w.push('c.category=?'); p.push(q.get('categoria')); }
    return { canales: (await db.prepare(`SELECT c.id, c.name, c.country, c.category, c.status, c.resolution, c.last_check, s.name fuente, s.terms_class
      FROM channels c LEFT JOIN channel_sources s ON s.id=c.source_id ${w.length ? 'WHERE ' + w.join(' AND ') : ''} ORDER BY c.country, c.name LIMIT 500`).bind(...p).all()).results,
      fuentes: (await db.prepare('SELECT id, name, url, terms_class, terms_url, terms_summary, allowed_use, last_review FROM channel_sources').all()).results };
  },
  async 'GET agentes'(db) {
    return { ejecuciones: (await db.prepare('SELECT agent, started, finished, status, summary, run_url, next_run FROM agent_runs ORDER BY started DESC LIMIT 100').all()).results,
      tareas: (await db.prepare('SELECT * FROM research_tasks ORDER BY id').all()).results };
  },
  async 'GET artefactos'(db) {
    return { artefactos: (await db.prepare('SELECT * FROM release_artifacts ORDER BY release_id DESC, name').all()).results };
  },
  async 'GET laboratorio'(db) {
    return { pruebas: (await db.prepare('SELECT * FROM test_runs ORDER BY run_at DESC LIMIT 200').all()).results,
      incidentes: (await db.prepare('SELECT * FROM system_incidents ORDER BY opened DESC LIMIT 100').all()).results,
      despliegues: (await db.prepare('SELECT * FROM deployment_history ORDER BY deployed DESC LIMIT 50').all()).results };
  },
  async 'POST reportes'(db, u, _id, req, env) {
    if ((req.headers.get('content-type') || '').split(';')[0] !== 'application/json') return err(415, 'se espera JSON');
    const raw = await req.text();
    if (raw.length > 4000) return err(413, 'demasiado grande');
    let b; try { b = JSON.parse(raw); } catch { return err(400, 'JSON invalido'); }
    if (b.sitio_web) return json({ ok: true });  // trampa para bots: se descarta en silencio
    const txt = (v, max) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
    const fab = txt(b.fabricante, 40), mod = txt(b.modelo, 60);
    if (!fab || !mod) return err(400, 'fabricante y modelo son obligatorios');
    if (!/^[\p{L}\p{N} ._\-\/()+]+$/u.test(fab + mod)) return err(400, 'caracteres no validos en fabricante o modelo');
    const anio = b.anio == null || b.anio === '' ? null : parseInt(b.anio, 10);
    if (anio !== null && !(anio >= 1995 && anio <= 2030)) return err(400, 'anio fuera de rango');
    const bool = v => (v === true ? 1 : v === false ? 0 : null);
    const resultados = ['no_probado', 'no_lee_usb', 'reproduce_archivos', 'ejecuta_app', 'otro'];
    const res = resultados.includes(b.resultado) ? b.resultado : 'no_probado';
    const ip = req.headers.get('cf-connecting-ip') || '0';
    const dia = new Date().toISOString().slice(0, 10);
    const ipHash = await sha256hex(`${ip}|${dia}|${env.REPORT_SALT || 'usbtv'}`);
    const n = (await db.prepare(`SELECT COUNT(*) n FROM tv_reports WHERE ip_hash=? AND created >= ?`).bind(ipHash, dia).first()).n;
    if (n >= 5) return err(429, 'limite diario alcanzado');
    const r = await db.prepare(`INSERT INTO tv_reports (created, manufacturer, model, year_approx, firmware, region, has_usb, has_ethernet, has_wifi, test_result, notes, ip_hash)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`).bind(new Date().toISOString(), fab, mod, anio, txt(b.firmware, 40) || null, txt(b.region, 40) || null,
      bool(b.usb), bool(b.ethernet), bool(b.wifi), res, txt(b.observaciones, 1000) || null, ipHash).run();
    return json({ ok: true, id: r.meta.last_row_id, estado: 'pendiente_investigacion',
      nota: 'Un reporte de usuario no se clasifica como compatibilidad verificada.' }, 201);
  },
  async 'POST avisos/preparado'(db, u, _id, req, env) {
    const { b, r } = await cuerpoJSON(req, 2000); if (r) return r;
    const v = validarPreparado(b); if (v.error) return err(400, v.error);
    if (await limiteDiario(db, req, env, 'preparado')) return err(429, 'limite diario alcanzado');
    const f = v.fila;
    const existe = await db.prepare('SELECT 1 FROM television_models WHERE id=?').bind(f.modelo_id).first();
    const res = await db.prepare(`INSERT OR IGNORE INTO usb_preparados (id, token_hash, creado, modelo_id, version_os, version_instalador, so_pc, origen)
      VALUES (?,?,?,?,?,?,?,?)`).bind(f.id, await sha256hex(f.token), new Date().toISOString(), existe ? f.modelo_id : 'otro',
      f.version_os, f.version_instalador, f.so_pc, f.origen).run();
    return json({ ok: true, nuevo: res.meta.changes === 1 }, res.meta.changes === 1 ? 201 : 200);
  },
  async 'POST avisos/arranque'(db, u, _id, req, env) {
    const { b, r } = await cuerpoJSON(req, 4000); if (r) return r;
    const v = validarArranque(b); if (v.error) return err(400, v.error);
    if (await limiteDiario(db, req, env, 'arranque')) return err(429, 'limite diario alcanzado');
    const f = v.fila;
    const p = await db.prepare('SELECT token_hash FROM usb_preparados WHERE id=?').bind(f.id).first();
    // Solo cuenta un pendrive que el instalador registro antes, con su token: frena avisos inventados.
    if (!p || p.token_hash !== await sha256hex(f.token)) return err(404, 'pendrive no registrado');
    const res = await db.prepare(`INSERT OR IGNORE INTO usb_arranques (usb_id, creado, version_os, arquitectura, clasificacion, senales)
      VALUES (?,?,?,?,?,?)`).bind(f.id, new Date().toISOString(), f.version_os, f.arquitectura, f.clasificacion, f.senales).run();
    return json({ ok: true, nuevo: res.meta.changes === 1, clasificacion: f.clasificacion,
      cuenta_como_tv: f.clasificacion === 'tv_candidato' }, res.meta.changes === 1 ? 201 : 200);
  },
  async 'GET contadores'(db) {
    const n = async (sql, ...p) => ((await db.prepare(sql).bind(...p).first()) || {}).n || 0;
    const arr = {};
    for (const x of (await db.prepare('SELECT clasificacion k, COUNT(*) n FROM usb_arranques GROUP BY 1').all()).results) arr[x.k] = x.n;
    const so = {};
    for (const x of (await db.prepare('SELECT so_pc k, COUNT(*) n FROM usb_preparados GROUP BY 1').all()).results) so[x.k] = x.n;
    return {
      usb_preparados: await n('SELECT COUNT(*) n FROM usb_preparados'),
      usb_preparados_por_so: so,
      tv_recuperados: arr.tv_candidato || 0,
      arranques_descartados: { emulacion: arr.emulacion || 0, pc_fisico: arr.pc_fisico || 0, placa_desarrollo: arr.placa_desarrollo || 0 },
      modelos: (await db.prepare(`SELECT p.modelo_id, COUNT(*) preparados,
          SUM(CASE WHEN a.clasificacion='tv_candidato' THEN 1 ELSE 0 END) tv_recuperados
        FROM usb_preparados p LEFT JOIN usb_arranques a ON a.usb_id=p.id GROUP BY 1 ORDER BY 2 DESC LIMIT 20`).all()).results,
      desde: ((await db.prepare('SELECT MIN(creado) n FROM usb_preparados').first()) || {}).n || null,
      nota: 'Avisos anonimos. Los autoriza la politica de privacidad que USBTV Installer muestra al empezar; sin aceptarla no se instala. '
        + 'Un arranque cuenta como TV recuperado solo si USBTV OS no detecto emulacion ni un PC: es un reporte automatico, no una verificacion fisica.'
    };
  },
};

export async function onRequest({ request, env, params }) {
  const u = new URL(request.url);
  const partes = [].concat(params.ruta || []);
  let clave = `${request.method} ${partes[0] || ''}`, id = null;
  if (partes[0] === 'modelos' && partes[1]) { clave = `${request.method} modelo`; id = decodeURIComponent(partes[1]); }
  if (partes[0] === 'avisos' && partes[1]) clave = `${request.method} avisos/${partes[1]}`;
  const h = rutas[clave];
  if (!h) return err(404, 'ruta desconocida');
  if (!env.DB) return err(503, 'base de datos no configurada');
  try { const r = await h(env.DB, u, id, request, env); return r instanceof Response ? r : json(r); }
  catch (e) { console.error('api', clave, e && e.message); return err(500, 'error interno'); }
}
