const { get, put, BlobPreconditionFailedError } = require('@vercel/blob');
const { createHmac, timingSafeEqual } = require('node:crypto');

module.exports = async function visitor(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).end();
  if (req.headers['sec-fetch-site'] === 'cross-site') return res.status(403).end();
  const token = process.env.BLOB_READ_WRITE_TOKEN;
  if (!token) return res.status(503).end();

  const sign = value => createHmac('sha256', token).update(value).digest('hex');
  const cookie = req.headers.cookie?.match(/(?:^|; )haptic_visitor=(\d+)\.([a-f0-9]{64})(?:;|$)/);
  if (cookie && timingSafeEqual(Buffer.from(cookie[2]), Buffer.from(sign(cookie[1])))) {
    return res.json({ number: Number(cookie[1]) });
  }

  const id = req.body?.id;
  if (typeof id !== 'string' || !/^[a-f0-9-]{36}$/.test(id)) return res.status(400).end();
  const path = 'visitor-counter.json';
  try {
    for (let attempt = 0; attempt < 8; attempt++) {
      const current = await get(path, { access: 'private', useCache: false });
      const state = current ? await new Response(current.stream).json() : { count: 0, recent: [] };
      const prior = state.recent.find(entry => entry[0] === id);
      const number = prior ? prior[1] : state.count + 1;
      if (!prior) {
        try {
          await put(path, JSON.stringify({count: number, recent: [...state.recent.slice(-511), [id, number]]}), {
            access: 'private', contentType: 'application/json', addRandomSuffix: false,
            allowOverwrite: Boolean(current), ...(current && { ifMatch: current.blob.etag })
          });
        } catch (error) {
          if (error instanceof BlobPreconditionFailedError || !current && /already exists/i.test(error.message)) continue;
          throw error;
        }
      }
      res.setHeader('Set-Cookie', 'haptic_visitor=' + number + '.' + sign(String(number)) +
        '; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=31536000');
      return res.json({ number });
    }
  } catch (error) {
    console.error('Visitor counter unavailable', error.name);
  }
  return res.status(503).end();
};
