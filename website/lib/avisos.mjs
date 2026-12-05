// Avisos anonimos de uso de USBTV (pendrive preparado / arranque reportado). Logica pura, sin Cloudflare:
// la usan website/functions/api/[[ruta]].js y las pruebas (node website/tests/test_avisos.mjs).
//
// Reglas de veracidad:
//  - Un arranque con cualquier senal de emulacion o virtualizacion se clasifica "emulacion" y NO cuenta como TV.
//  - Un arranque x86/x86_64 fisico es un PC ("pc_fisico"), no un televisor: tampoco cuenta como TV.
//  - Una placa de desarrollo reconocible (Raspberry Pi, etc.) es "placa_desarrollo": no cuenta como TV.
//  - Solo queda "tv_candidato": ARM/MIPS sin senales de emulacion. Es un reporte automatico, no una verificacion fisica.

export const ID_RE = /^[0-9a-f]{32}$/;
export const SO = ['windows', 'macos', 'linux', 'otro'];
export const ORIGENES = ['installer_gui', 'app', 'app-macos', 'app-windows', 'app-linux', 'cli'];
export const LIMITE_DIA = { preparado: 20, arranque: 10 };

// Fabricantes y productos de maquinas virtuales tal como aparecen en DMI, cpuinfo o device tree.
const VM_RE = /qemu|bochs|seabios|virtualbox|innotek|vmware|kvm|xen|hyper-?v|parallels|bhyve|openstack|google compute|virtual machine|linux,dummy-virt|cloud hypervisor|firecracker|goldfish|ranchu|android-x86 emulator/i;
// Vendedores PCI de dispositivos virtuales: virtio (1af4), QEMU/bochs VGA (1234), VMware (15ad), VirtualBox (80ee), Red Hat (1b36).
const PCI_VM = new Set(['0x1af4', '0x1234', '0x15ad', '0x80ee', '0x1b36']);
const PLACAS_RE = /raspberry|rock ?pi|rockchip evb|orange ?pi|odroid|khadas|pine64|pinebook|beagle|jetson|banana ?pi|libre computer|nanopi|radxa|tinker/i;

const txt = (v, max) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
const limpio = (v, max) => txt(v, max).replace(/[^\p{L}\p{N} ._\-\/(),+:#]/gu, '');

export function normalizarArquitectura(a) {
  const s = txt(a, 40).toLowerCase();
  if (/^(x86_64|amd64|x64)$/.test(s)) return 'x86_64';
  if (/^(x86|i[3-6]86)$/.test(s)) return 'x86';
  if (/^(arm64|aarch64|arm64-v8a)$/.test(s)) return 'arm64';
  if (/^(arm|armv7l?|armeabi(-v7a)?|armhf|armel)$/.test(s)) return 'arm';
  if (/^mips/.test(s)) return 'mips';
  return 'otra';
}

/** Devuelve {clasificacion, motivos[]} a partir de las senales que manda USBTV OS. Nunca confia en un solo campo
 * "emulado=false": revisa todas las senales y cualquier indicio de virtualizacion descarta el arranque. */
export function clasificarArranque(b) {
  const s = (b && typeof b.senales === 'object' && b.senales) || {};
  const motivos = [];
  if (b && b.emulado === true) motivos.push('el sistema detecto emulacion');
  if (s.hipervisor === true) motivos.push('cpuinfo: bandera hypervisor');
  for (const k of ['dmi_vendor', 'dmi_producto', 'dmi_bios', 'cpu_modelo', 'dt_modelo', 'dt_compatible', 'hardware']) {
    const v = txt(s[k], 120);
    if (v && VM_RE.test(v)) motivos.push(`${k}: ${v}`);
  }
  for (const p of Array.isArray(s.pci_vendors) ? s.pci_vendors.slice(0, 64) : []) {
    const v = txt(p, 8).toLowerCase();
    if (PCI_VM.has(v)) motivos.push(`pci: ${v}`);
  }
  if (motivos.length) return { clasificacion: 'emulacion', motivos };
  const arq = normalizarArquitectura(b && b.arquitectura);
  if (arq === 'x86' || arq === 'x86_64') return { clasificacion: 'pc_fisico', motivos: [`arquitectura ${arq}: PC, no televisor`] };
  const dt = `${txt(s.dt_modelo, 120)} ${txt(s.dt_compatible, 200)} ${txt(s.hardware, 120)}`;
  if (PLACAS_RE.test(dt)) return { clasificacion: 'placa_desarrollo', motivos: [`placa reconocida: ${dt.trim()}`] };
  if (arq === 'otra') return { clasificacion: 'emulacion', motivos: ['arquitectura desconocida: se descarta por precaucion'] };
  return { clasificacion: 'tv_candidato', motivos: [`arquitectura ${arq} sin senales de emulacion`] };
}

/** Valida el aviso "pendrive preparado". Devuelve {error} o {fila}. */
export function validarPreparado(b) {
  if (!b || typeof b !== 'object') return { error: 'cuerpo invalido' };
  if (b.consentimiento !== true) return { error: 'sin consentimiento no se registra nada' };
  if (b.simulacion === true) return { error: 'una preparacion simulada no se cuenta' };
  const id = txt(b.id, 32), token = txt(b.token, 64);
  if (!ID_RE.test(id)) return { error: 'id invalido' };
  if (!/^[0-9a-f]{32,64}$/.test(token)) return { error: 'token invalido' };
  const modelo = txt(b.modelo, 80);
  const so = SO.includes(b.so) ? b.so : 'otro';
  const origen = ORIGENES.includes(b.origen) ? b.origen : 'cli';
  return { fila: { id, token, modelo_id: /^[a-z0-9][a-z0-9._-]{0,79}$/.test(modelo) ? modelo : 'otro',
    version_os: limpio(b.version_os, 40) || null, version_instalador: limpio(b.version_instalador, 40) || null, so_pc: so, origen } };
}

/** Valida el aviso "arranque". Devuelve {error} o {fila}. */
export function validarArranque(b) {
  if (!b || typeof b !== 'object') return { error: 'cuerpo invalido' };
  const id = txt(b.id, 32), token = txt(b.token, 64);
  if (!ID_RE.test(id)) return { error: 'id invalido' };
  if (!/^[0-9a-f]{32,64}$/.test(token)) return { error: 'token invalido' };
  const c = clasificarArranque(b);
  const s = (typeof b.senales === 'object' && b.senales) || {};
  const senales = { motivos: c.motivos };
  for (const k of ['dmi_vendor', 'dmi_producto', 'cpu_modelo', 'dt_modelo', 'hardware', 'abi']) if (txt(s[k], 120)) senales[k] = limpio(s[k], 120);
  return { fila: { id, token, version_os: limpio(b.version_os, 40) || null, arquitectura: normalizarArquitectura(b.arquitectura),
    clasificacion: c.clasificacion, senales: JSON.stringify(senales).slice(0, 1500) } };
}
