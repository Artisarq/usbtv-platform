-- USBTV: base D1 del portal (proyeccion consultable; la fuente versionada es el repositorio GitHub).
-- NULL = desconocido. Ningun dato de usuario identifica personas (sin serie, sin correo, sin IP en claro).
PRAGMA foreign_keys = ON;

CREATE TABLE manufacturers (id TEXT PRIMARY KEY, name TEXT NOT NULL UNIQUE, country TEXT, notes TEXT);
CREATE TABLE chipsets (id TEXT PRIMARY KEY, vendor TEXT NOT NULL, family TEXT, model TEXT, architecture TEXT, cpu TEXT,
  ram_mb INTEGER, notes TEXT, last_review TEXT NOT NULL);
CREATE TABLE board_revisions (id TEXT PRIMARY KEY, manufacturer_id TEXT REFERENCES manufacturers(id), code TEXT NOT NULL,
  chipset_id TEXT REFERENCES chipsets(id), notes TEXT);
CREATE TABLE television_models (id TEXT PRIMARY KEY, manufacturer_id TEXT NOT NULL REFERENCES manufacturers(id),
  model TEXT NOT NULL, is_family INTEGER NOT NULL DEFAULT 0, year_from INTEGER, year_to INTEGER, region TEXT,
  board_revision_id TEXT REFERENCES board_revisions(id), chipset_id TEXT REFERENCES chipsets(id), architecture TEXT,
  ram_mb INTEGER, smart INTEGER, usb TEXT, network TEXT, media_formats TEXT, research_status TEXT NOT NULL DEFAULT 'pendiente',
  compatibility_level TEXT NOT NULL DEFAULT 'investigacion_insuficiente', notes TEXT, last_review TEXT NOT NULL,
  CHECK (compatibility_level IN ('fisica_verificada','documentada','experimental','parcial','mecanismo_no_identificado',
                                 'investigacion_insuficiente','incompatible_restricciones')));
CREATE INDEX idx_tv_mfr ON television_models(manufacturer_id);
CREATE INDEX idx_tv_model ON television_models(model);
CREATE INDEX idx_tv_year ON television_models(year_from, year_to);
CREATE TABLE firmware_licenses (id TEXT PRIMARY KEY, name TEXT NOT NULL, redistribution TEXT NOT NULL, url TEXT);
CREATE TABLE firmware_versions (id TEXT PRIMARY KEY, model_id TEXT REFERENCES television_models(id) ON DELETE CASCADE,
  chipset_id TEXT REFERENCES chipsets(id), version TEXT NOT NULL, os TEXT, bootloader_id TEXT, file_name TEXT, bytes INTEGER,
  sha256 TEXT, published TEXT, researched TEXT NOT NULL, license_id TEXT REFERENCES firmware_licenses(id), notes TEXT);
CREATE INDEX idx_fw_model ON firmware_versions(model_id);
CREATE TABLE firmware_sources (id INTEGER PRIMARY KEY AUTOINCREMENT, firmware_id TEXT NOT NULL REFERENCES firmware_versions(id) ON DELETE CASCADE,
  kind TEXT NOT NULL, url TEXT NOT NULL, retrieved TEXT NOT NULL, http_status INTEGER);
CREATE TABLE bootloaders (id TEXT PRIMARY KEY, name TEXT NOT NULL, vendor TEXT, notes TEXT);
CREATE TABLE execution_methods (id TEXT PRIMARY KEY, name TEXT NOT NULL, priority INTEGER NOT NULL, permanent_change INTEGER NOT NULL,
  description TEXT);
CREATE TABLE platform_adapters (id TEXT PRIMARY KEY, name TEXT NOT NULL, architecture TEXT, app_format TEXT, load_method TEXT,
  status TEXT NOT NULL, path TEXT, notes TEXT);
CREATE TABLE compatibility_results (id INTEGER PRIMARY KEY AUTOINCREMENT, model_id TEXT NOT NULL REFERENCES television_models(id) ON DELETE CASCADE,
  method_id TEXT REFERENCES execution_methods(id), adapter_id TEXT REFERENCES platform_adapters(id),
  evidence_kind TEXT NOT NULL CHECK (evidence_kind IN ('documentacion_oficial','fuente_secundaria','comunidad','prueba_simulada',
    'prueba_emulada','prueba_hardware_equivalente','prueba_tv_real','reporte_usuario')),
  result TEXT NOT NULL, claim TEXT NOT NULL, url TEXT, recorded TEXT NOT NULL);
CREATE INDEX idx_cr_model ON compatibility_results(model_id);
CREATE TABLE research_tasks (id TEXT PRIMARY KEY, component TEXT, objective TEXT NOT NULL, status TEXT NOT NULL,
  depends_on TEXT, started TEXT, last_run TEXT, next_action TEXT, block_reason TEXT, acceptance TEXT, result TEXT);
CREATE TABLE research_evidence (id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT REFERENCES research_tasks(id) ON DELETE CASCADE,
  model_id TEXT REFERENCES television_models(id), kind TEXT NOT NULL, claim TEXT NOT NULL, url TEXT, retrieved TEXT NOT NULL);
CREATE TABLE channel_sources (id TEXT PRIMARY KEY, name TEXT NOT NULL, url TEXT NOT NULL,
  terms_class TEXT NOT NULL CHECK (terms_class IN ('oficial_publica','referencia_oficial','agregador_terceros','sin_condiciones','prohibida')),
  terms_url TEXT, terms_summary TEXT, allowed_use TEXT NOT NULL CHECK (allowed_use IN ('publicar_enlace','importar_en_dispositivo','no_usar')),
  last_review TEXT NOT NULL);
CREATE TABLE channels (id TEXT PRIMARY KEY, source_id TEXT REFERENCES channel_sources(id), name TEXT NOT NULL, country TEXT,
  category TEXT, url TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'sin_verificar', resolution TEXT, last_check TEXT);
CREATE INDEX idx_ch_country ON channels(country, category);
CREATE TABLE channel_checks (id INTEGER PRIMARY KEY AUTOINCREMENT, channel_id TEXT NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
  checked TEXT NOT NULL, ok INTEGER NOT NULL, video INTEGER, audio INTEGER, resolution TEXT, detail TEXT);
CREATE INDEX idx_cc_channel ON channel_checks(channel_id, checked);
CREATE TABLE releases (id TEXT PRIMARY KEY, version TEXT NOT NULL, published TEXT, notes TEXT, url TEXT);
CREATE TABLE release_artifacts (id TEXT PRIMARY KEY, release_id TEXT REFERENCES releases(id), name TEXT NOT NULL, kind TEXT,
  architecture TEXT, platform TEXT, bytes INTEGER, sha256 TEXT NOT NULL, signature TEXT, validation TEXT NOT NULL,
  storage_state TEXT NOT NULL, download_url TEXT, license TEXT);
CREATE TABLE test_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, suite TEXT NOT NULL, kind TEXT NOT NULL, result TEXT NOT NULL,
  run_at TEXT NOT NULL, commit_sha TEXT, url TEXT);
CREATE TABLE agent_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, agent TEXT NOT NULL, started TEXT NOT NULL, finished TEXT,
  status TEXT NOT NULL, summary TEXT, run_url TEXT, next_run TEXT);
CREATE INDEX idx_ar_agent ON agent_runs(agent, started);
CREATE TABLE deployment_history (id INTEGER PRIMARY KEY AUTOINCREMENT, target TEXT NOT NULL, deployed TEXT NOT NULL, commit_sha TEXT,
  status TEXT NOT NULL, url TEXT, verification TEXT);
CREATE TABLE system_incidents (id INTEGER PRIMARY KEY AUTOINCREMENT, opened TEXT NOT NULL, closed TEXT, component TEXT NOT NULL,
  severity TEXT NOT NULL, title TEXT NOT NULL, detail TEXT, status TEXT NOT NULL DEFAULT 'abierto');
-- Reportar mi televisor: sin datos personales; ip_hash = SHA-256(IP + sal diaria), solo para limitar abuso.
CREATE TABLE tv_reports (id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT NOT NULL, manufacturer TEXT NOT NULL, model TEXT NOT NULL,
  year_approx INTEGER, firmware TEXT, region TEXT, has_usb INTEGER, has_ethernet INTEGER, has_wifi INTEGER, test_result TEXT,
  notes TEXT, ip_hash TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pendiente_investigacion');
CREATE INDEX idx_rep_ip ON tv_reports(ip_hash, created);
