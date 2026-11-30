// Protección con contraseña para la web de descargas (Vercel Routing Middleware).
// La contraseña se configura en Vercel › Settings › Environment Variables › SITE_PASSWORD.
// Al entrar una vez, el móvil la recuerda durante un año (cookie).

export const config = { matcher: '/:path*' };

const COOKIE = 'lpa_session';

async function tokenFor(pw) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('lapreviapp-web:' + pw));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function loginPage(error) {
  const html = `<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><title>LaPreviapp · Entrar</title>
<meta name="theme-color" content="#6E88F9">
<style>
*{box-sizing:border-box}body{margin:0;min-height:100dvh;display:grid;place-items:center;background:#6E88F9;
font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;color:#111;padding:24px}
form{width:100%;max-width:360px;background:#fff;border:3px solid #111;border-radius:24px;padding:28px 22px;box-shadow:8px 8px 0 #111}
h1{margin:0 0 4px;font-size:26px;font-weight:900;letter-spacing:-.5px}p{margin:0 0 20px;color:#555;font-size:15px}
input{width:100%;font-size:18px;padding:14px 16px;border:2px solid #111;border-radius:14px;outline:none}
input:focus{box-shadow:0 0 0 3px #6E88F955}
button{margin-top:14px;width:100%;font-size:18px;font-weight:800;padding:15px;border:2px solid #111;border-radius:14px;background:#111;color:#fff}
.err{color:#b3261e;font-weight:600;margin:12px 0 0;font-size:15px}
</style></head><body><form method="post" action="/login">
<h1>LaPreviapp</h1><p>Carruseles listos para descargar</p>
<input type="password" name="password" placeholder="Contraseña" autocomplete="current-password" autofocus required>
<button type="submit">Entrar</button>${error ? '<div class="err">Contraseña incorrecta</div>' : ''}
</form></body></html>`;
  return new Response(html, {
    status: error ? 401 : 200,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' },
  });
}

export default async function middleware(request) {
  const pw = process.env.SITE_PASSWORD;
  if (!pw) {
    return new Response('Falta configurar SITE_PASSWORD en Vercel (Settings › Environment Variables) y volver a desplegar.', {
      status: 500, headers: { 'content-type': 'text/plain; charset=utf-8' },
    });
  }
  const url = new URL(request.url);
  const expected = await tokenFor(pw);

  if (url.pathname === '/login' && request.method === 'POST') {
    const form = await request.formData();
    if (form.get('password') === pw) {
      return new Response(null, {
        status: 303,
        headers: {
          location: '/',
          'set-cookie': `${COOKIE}=${expected}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`,
        },
      });
    }
    await new Promise((r) => setTimeout(r, 800)); // frena intentos a lo bruto
    return loginPage(true);
  }

  if (url.pathname === '/logout') {
    return new Response(null, {
      status: 303,
      headers: { location: '/', 'set-cookie': `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` },
    });
  }

  const m = (request.headers.get('cookie') || '').match(/(?:^|;\s*)lpa_session=([a-f0-9]{64})/);
  if (m && m[1] === expected) return; // sesión válida: sigue a la web
  return loginPage(false);
}
