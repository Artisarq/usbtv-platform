-- NotBrowser · entidades de datos (sección 143, directiva LB-2026-12-05c).
-- Este esquema describe los registros que NotBrowser guarda EN EL EQUIPO. No es una base central: nada de esto se
-- envía a USBTV. En la app, las cinco primeras tablas viven en el almacenamiento local del escritorio
-- (localStorage del origen https://appassets.androidplatform.net, claves nb.v1.*) y oauth_connection en
-- SharedPreferences privadas de Android. browser_test vive en el repositorio (evidencias de pruebas).
-- Tokens reales: NUNCA en estas tablas. secure_token_ref apunta a la clave del Android Keystore que los cifra.

CREATE TABLE desktop_preference (
  id              TEXT PRIMARY KEY,            -- 'default'
  profile_id      TEXT NOT NULL,               -- 'auto' o un id de notbrowser/desktop/profiles.json
  scale           REAL NOT NULL CHECK (scale IN (1, 1.25, 1.5)),
  theme           TEXT NOT NULL CHECK (theme IN ('pared', 'contraste')),
  history_enabled INTEGER NOT NULL CHECK (history_enabled IN (0, 1))
  -- extensiones locales no exportables: engine, light_mode
);

CREATE TABLE bookmark (
  id         TEXT PRIMARY KEY,
  title      TEXT NOT NULL,
  url        TEXT NOT NULL CHECK (url LIKE 'https://%' OR url LIKE 'http://%'),
  created_at TEXT NOT NULL                     -- ISO 8601 UTC
);

CREATE TABLE window_state (
  id         TEXT PRIMARY KEY,                 -- w1, w2...
  session_id TEXT NOT NULL,
  bounds     TEXT NOT NULL,                    -- JSON {x,y,w,h} en px CSS
  state      TEXT NOT NULL CHECK (state IN ('normal', 'minimized', 'maximized', 'closed'))
);

CREATE TABLE download (
  id        TEXT PRIMARY KEY,
  status    TEXT NOT NULL CHECK (status IN ('eligiendo destino', 'descargando', 'completada', 'cancelada', 'error')),
  bytes     INTEGER NOT NULL DEFAULT 0,
  local_ref TEXT                               -- URI content:// elegida con el selector de Android; NULL si no se guardó
);

CREATE TABLE oauth_connection (
  id               TEXT PRIMARY KEY,           -- 'google-1'
  provider         TEXT NOT NULL CHECK (provider = 'google'),
  account_label    TEXT,                       -- correo mostrado; no se exporta
  scopes           TEXT NOT NULL,              -- ámbitos concedidos (mínimos: openid email drive.file)
  status           TEXT NOT NULL CHECK (status IN ('conectada', 'desconectada')),
  secure_token_ref TEXT                        -- 'androidkeystore:notbrowser-oauth-v1' o 'memoria:sesion'
);

CREATE TABLE browser_test (
  id             TEXT PRIMARY KEY,             -- TF097..TF136, TNF..., N00..N10
  profile_id     TEXT NOT NULL,                -- p. ej. laboratorio-x86_64 (QEMU) o desarrollo-chromium
  engine_version TEXT NOT NULL,                -- versión del WebView o de Chromium
  result         TEXT NOT NULL CHECK (result IN ('PASA', 'FALLA', 'PENDIENTE')),
  evidence_id    TEXT NOT NULL                 -- ruta en evidence/notbrowser/
);
-- Historial (optativo) usa la clave local nb.v1.history; se borra de forma efectiva con "Borrar todo".
-- Exportaciones públicas (NBStore.exportPublic): solo preferencias y conteos; nunca cuentas, historial ni archivos.
