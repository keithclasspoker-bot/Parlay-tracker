const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const HOST = '127.0.0.1';
const PORT = Number(process.env.PORT || 8787);
const ROOT = __dirname;
let apiKey = '';

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${HOST}:${PORT}`);
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'no-referrer');

  if (req.method === 'GET' && url.pathname === '/api/status') {
    return json(res, 200, { connected: Boolean(apiKey) });
  }

  if (req.method === 'GET' && url.pathname === '/api/sports') {
    if (!apiKey) return json(res, 401, { error: 'Connect a feed first.' });
    try {
      const upstream = await fetch('https://api.the-odds-api.com/v4/sports/', {
        headers: { 'x-api-key': apiKey },
        signal: AbortSignal.timeout(12000)
      });
      if (!upstream.ok) return json(res, upstream.status, { error: await providerError(upstream) });
      return json(res, 200, await upstream.json());
    } catch (error) {
      return json(res, 502, { error: error.message || 'Could not retrieve sports list.' });
    }
  }

  if (req.method === 'POST' && url.pathname === '/api/connect') {
    try {
      const body = await readJson(req);
      const candidate = String(body.apiKey || '').trim();
      if (!candidate) return json(res, 400, { error: 'Enter an API key.' });
      const check = await fetch('https://api.the-odds-api.com/v4/sports/', {
        headers: { 'x-api-key': candidate },
        signal: AbortSignal.timeout(12000)
      });
      if (!check.ok) return json(res, check.status, { error: await providerError(check) });
      apiKey = candidate;
      return json(res, 200, { connected: true });
    } catch (error) {
      return json(res, 502, { error: error.message || 'Could not reach The Odds API.' });
    }
  }

  if (req.method === 'POST' && url.pathname === '/api/disconnect') {
    apiKey = '';
    return json(res, 200, { connected: false });
  }

  if (req.method === 'GET' && url.pathname === '/api/scores') {
    if (!apiKey) return json(res, 401, { error: 'Connect a feed first.' });
    const sportKey = url.searchParams.get('sportKey') || '';
    if (!/^[a-z0-9_]+$/i.test(sportKey)) return json(res, 400, { error: 'Invalid sport key.' });
    try {
      const upstream = await fetch(`https://api.the-odds-api.com/v4/sports/${encodeURIComponent(sportKey)}/scores/`, {
        headers: { 'x-api-key': apiKey },
        signal: AbortSignal.timeout(12000)
      });
      if (!upstream.ok) return json(res, upstream.status, { error: await providerError(upstream) });
      const scores = await upstream.json();
      return json(res, 200, {
        scores,
        quota: {
          remaining: upstream.headers.get('x-requests-remaining'),
          used: upstream.headers.get('x-requests-used'),
          cost: upstream.headers.get('x-requests-last')
        }
      });
    } catch (error) {
      return json(res, 502, { error: error.message || 'Could not retrieve scores.' });
    }
  }

  if (req.method !== 'GET') return json(res, 405, { error: 'Method not allowed.' });
  const requested = url.pathname === '/' ? '/index.html' : url.pathname;
  const target = path.resolve(ROOT, `.${requested}`);
  if (!target.startsWith(ROOT + path.sep) && target !== path.join(ROOT, 'index.html')) {
    return json(res, 403, { error: 'Forbidden.' });
  }
  fs.readFile(target, (error, data) => {
    if (error) return json(res, 404, { error: 'Not found.' });
    res.writeHead(200, { 'Content-Type': target.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream' });
    res.end(data);
  });
});

function json(res, status, value) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(value));
}

function readJson(req) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', chunk => {
      raw += chunk;
      if (raw.length > 8192) reject(new Error('Request too large.'));
    });
    req.on('end', () => {
      try { resolve(JSON.parse(raw || '{}')); } catch { reject(new Error('Invalid JSON.')); }
    });
    req.on('error', reject);
  });
}

async function providerError(response) {
  const body = await response.text();
  try { return JSON.parse(body).message || JSON.parse(body).error || `Provider returned ${response.status}.`; }
  catch { return `Provider returned ${response.status}.`; }
}

server.listen(PORT, HOST, () => {
  console.log(`SWEAT is running at http://${HOST}:${PORT}`);
  console.log('This server is available only on this computer. Keep this window open while using SWEAT.');
});
