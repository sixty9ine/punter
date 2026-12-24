/**
 * Cloudflare Worker proxy snippet for footballbettingoddstoday.com/book-bet/
 *
 * Add this at the TOP of your existing Worker's fetch(request, env, ctx) handler,
 * before your site's normal routing/static asset response.
 *
 * Set PUNTER_ORIGIN in your Worker variables (e.g. https://your-punter-app.up.railway.app)
 * with NO trailing slash.
 */
export async function maybeProxyBookBet(request, env) {
  const url = new URL(request.url);

  // Only handle /book-bet and /book-bet/*
  if (url.pathname !== '/book-bet' && !url.pathname.startsWith('/book-bet/')) {
    return null;
  }

  // Ensure trailing slash so relative assets (style.css, app.js, api/...) resolve under /book-bet/
  if (url.pathname === '/book-bet') {
    url.pathname = '/book-bet/';
    return Response.redirect(url.toString(), 301);
  }

  const origin = (env?.PUNTER_ORIGIN || 'https://punter-origin.footballbettingoddstoday.com').replace(/\/$/, '');
  const targetUrl = `${origin}${url.pathname}${url.search}`;

  const headers = new Headers(request.headers);
  headers.delete('host');
  headers.set('x-forwarded-host', url.host);
  headers.set('x-forwarded-proto', url.protocol.replace(':', ''));

  const hasBody = request.method !== 'GET' && request.method !== 'HEAD';
  const upstreamResponse = await fetch(targetUrl, {
    method: request.method,
    headers,
    body: hasBody ? request.body : undefined,
    redirect: 'manual',
  });

  // Return upstreamResponse directly so SSE streams (/book-bet/api/curate) pass through live.
  const responseHeaders = new Headers(upstreamResponse.headers);
  if (url.pathname.startsWith('/book-bet/api/curate')) {
    responseHeaders.set('Cache-Control', 'no-cache');
    responseHeaders.set('X-Accel-Buffering', 'no');
  }

  return new Response(upstreamResponse.body, {
    status: upstreamResponse.status,
    statusText: upstreamResponse.statusText,
    headers: responseHeaders,
  });
}

/*
 * Usage inside your existing Worker:
 *
 *   import { maybeProxyBookBet } from './cloudflare-worker-proxy.js';
 *
 *   export default {
 *     async fetch(request, env, ctx) {
 *       const proxied = await maybeProxyBookBet(request, env);
 *       if (proxied) return proxied;
 *
 *       // ...your existing footballbettingoddstoday.com Worker code...
 *     },
 *   };
 */
