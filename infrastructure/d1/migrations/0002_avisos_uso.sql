-- Avisos anonimos y voluntarios (con consentimiento en el instalador): pendrives preparados y arranques reportados.
-- No se guarda la IP ni datos personales. Solo: id aleatorio del pendrive, modelo elegido del catalogo, version,
-- sistema del PC y, al arrancar, la arquitectura y las senales usadas para descartar emulacion.
CREATE TABLE IF NOT EXISTS usb_preparados (
  id TEXT PRIMARY KEY,                 -- 32 hex aleatorios generados por el instalador
  token_hash TEXT NOT NULL,            -- SHA-256 del token que se guarda solo en el pendrive
  creado TEXT NOT NULL,
  modelo_id TEXT NOT NULL,             -- id del catalogo o 'otro'
  version_os TEXT,
  version_instalador TEXT,
  so_pc TEXT NOT NULL,                 -- windows | macos | linux | otro
  origen TEXT NOT NULL                 -- installer_gui | app | cli
);
CREATE INDEX IF NOT EXISTS idx_prep_creado ON usb_preparados(creado);

CREATE TABLE IF NOT EXISTS usb_arranques (
  usb_id TEXT PRIMARY KEY REFERENCES usb_preparados(id),  -- un arranque contado por pendrive
  creado TEXT NOT NULL,
  version_os TEXT,
  arquitectura TEXT NOT NULL,
  clasificacion TEXT NOT NULL,         -- tv_candidato | pc_fisico | placa_desarrollo | emulacion
  senales TEXT NOT NULL                -- JSON con las senales de emulacion/hardware que decidieron la clasificacion
);
CREATE INDEX IF NOT EXISTS idx_arr_clas ON usb_arranques(clasificacion);

-- Limite anti-spam por origen y dia. La clave es SHA-256(IP|dia|sal secreta): no permite recuperar la IP y las filas
-- de dias anteriores se borran en cada aviso.
CREATE TABLE IF NOT EXISTS avisos_limite (
  clave TEXT PRIMARY KEY,
  dia TEXT NOT NULL,
  n INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_lim_dia ON avisos_limite(dia);
