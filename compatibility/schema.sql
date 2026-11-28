-- ReSmart Compatibility Engine - esquema SQLite.
-- Regla central: el estado de compatibilidad de un modelo se DERIVA de su evidencia (ver engine.py),
-- no se escribe a mano. Un campo vacio (NULL) significa "desconocido", nunca "no aplica".

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS platform (
    id              TEXT PRIMARY KEY,          -- p.ej. 'mstar-mips-legacy'
    vendor          TEXT NOT NULL,             -- MStar, MediaTek, Samsung SoC...
    family          TEXT,
    architecture    TEXT,                      -- ARM, ARM64, MIPS (NULL = desconocido)
    cpu             TEXT,
    frequency_mhz   INTEGER,
    ram_mb          INTEGER,
    flash_mb        INTEGER,
    os              TEXT,
    bootloader      TEXT,
    usb_controller  TEXT,
    display         TEXT,
    audio           TEXT,
    decoders        TEXT,
    gpu             TEXT,
    network         TEXT,
    interfaces      TEXT,
    external_exec   TEXT,                      -- mecanismos de ejecucion externa conocidos
    limitations     TEXT,
    documentation   TEXT,
    notes           TEXT,
    last_review     TEXT NOT NULL              -- fecha ISO
);

CREATE TABLE IF NOT EXISTS tv_model (
    id               TEXT PRIMARY KEY,         -- 'samsung-orsay-2012-2014' o un modelo exacto
    manufacturer     TEXT NOT NULL,
    model            TEXT NOT NULL,            -- modelo comercial o patron de familia
    is_family        INTEGER NOT NULL DEFAULT 0, -- 1 = representa una familia, no un modelo exacto
    year_from        INTEGER,
    year_to          INTEGER,
    region           TEXT,
    board_revision   TEXT,
    platform_id      TEXT REFERENCES platform(id),
    processor        TEXT,
    architecture     TEXT,
    firmware         TEXT,
    bootloader       TEXT,
    memory_mb        INTEGER,
    connectivity     TEXT,                     -- 'ethernet', 'wifi', 'ethernet,wifi', 'ninguna'
    exec_mechanism   TEXT,                     -- usb_app_loader | usb_boot | recovery_boot | chainload | network_devmode | navegador_web | ninguno
    app_format       TEXT,                     -- html-tizen-wgt, html-orsay, elf-arm-static, apk...
    drivers          TEXT,
    risk_level       TEXT NOT NULL DEFAULT 'desconocido', -- bajo | medio | alto | desconocido
    restriction_conflicts TEXT,                -- restricciones de la seccion 3 que el mecanismo violaria
    notes            TEXT,
    last_review      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id      TEXT REFERENCES tv_model(id) ON DELETE CASCADE,
    platform_id   TEXT REFERENCES platform(id) ON DELETE CASCADE,
    kind          TEXT NOT NULL CHECK (kind IN (
                    'documentacion_oficial',   -- pagina/manual del fabricante
                    'fuente_secundaria',       -- prensa, blogs
                    'comunidad',               -- foros, repositorios de terceros
                    'prueba_simulada',
                    'prueba_emulada',
                    'prueba_hardware_equivalente',
                    'prueba_tv_real')),
    result        TEXT NOT NULL CHECK (result IN ('apoya','contradice','informativo','exito','parcial','fallo')),
    claim         TEXT NOT NULL,               -- que afirma la evidencia, en una frase
    url           TEXT,
    quote         TEXT,                        -- cita textual breve
    license       TEXT,
    retrieved     TEXT NOT NULL,               -- fecha ISO de consulta
    recorded_by   TEXT NOT NULL DEFAULT 'ReSmart Research (ciclo 1)'
);

CREATE INDEX IF NOT EXISTS idx_model_mfr ON tv_model(manufacturer);
CREATE INDEX IF NOT EXISTS idx_evidence_model ON evidence(model_id);
