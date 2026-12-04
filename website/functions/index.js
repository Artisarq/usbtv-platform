// Enruta solo la raiz "/" segun el dominio (Cloudflare Pages Functions, plan gratuito).
//   usbtv.win, www.usbtv.win y cualquier otro -> portal comercial (index.html estatico)
//   app.usbtv.win                              -> inicio de la plataforma funcional (/plataforma)
// Las demas rutas (/descargas, /compatibilidad, /assets/...) son archivos estaticos comunes a ambos dominios,
// asi los enlaces antiguos de usbtv.win siguen funcionando. Esta funcion solo se invoca en "/".
export const PLATAFORMA = new Set(["app.usbtv.win"]);

export async function onRequest({ request, env, next }) {
  const url = new URL(request.url);
  if (!PLATAFORMA.has(url.hostname)) return next();
  const r = await env.ASSETS.fetch(new URL("/plataforma", url), request);
  const h = new Headers(r.headers);
  h.set("X-USBTV-Sitio", "plataforma");
  return new Response(r.body, { status: r.status, headers: h });
}
