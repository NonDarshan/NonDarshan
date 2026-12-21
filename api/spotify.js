// Shows what you're playing on Spotify, or the last song you played.
const PROFILE = 'https://open.spotify.com/user/31bla26ubpflmvbqqhc3lzqzsvue';
const SCOPES = 'user-read-currently-playing user-read-recently-played';

async function getToken(params) {
  const { SPOTIFY_CLIENT_ID: id, SPOTIFY_CLIENT_SECRET: secret } = process.env;
  const r = await fetch('https://accounts.spotify.com/api/token', {
    method: 'POST',
    headers: {
      Authorization: 'Basic ' + Buffer.from(`${id}:${secret}`).toString('base64'),
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams(params),
  });
  return r.json();
}

async function player(path, access) {
  const r = await fetch('https://api.spotify.com/v1/me/player/' + path, {
    headers: { Authorization: 'Bearer ' + access },
  });
  if (r.status === 204) return null;
  if (!r.ok) throw new Error('Spotify answered ' + r.status);
  return r.json();
}

const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const cut = (s, n) => ([...s].length > n ? [...s].slice(0, n - 1).join('') + '…' : s);

function card({ status, title, artist, art, live }) {
  const bars = live
    ? [0, 1, 2, 3, 4, 5, 6].map((i) => `<rect class="q" x="${196 + i * 13}" y="156" width="8" height="22" rx="4" style="animation-delay:-${i * 0.27}s"/>`).join('')
    : '';
  const cover = art
    ? `<image x="32" y="32" width="136" height="136" clip-path="url(#a)" href="${art}"/>`
    : '<rect x="32" y="32" width="136" height="136" rx="18" fill="#fff" fill-opacity=".7"/><text x="100" y="120" font-size="58" text-anchor="middle" fill="#6f74d8">♫</text>';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="200" viewBox="0 0 640 200" font-family="ui-rounded,'SF Pro Rounded',Nunito,'Segoe UI',Helvetica,Arial,sans-serif">
<defs><clipPath id="c"><rect width="640" height="200" rx="30"/></clipPath><clipPath id="a"><rect x="32" y="32" width="136" height="136" rx="18"/></clipPath><clipPath id="t"><rect x="190" y="20" width="420" height="130"/></clipPath>
<filter id="b" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="32"/></filter></defs>
<style>.q{fill:#6f74d8;animation:q 1.1s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:bottom}@keyframes q{from{transform:scaleY(.25)}to{transform:scaleY(1)}}@media(prefers-reduced-motion:reduce){.q{animation:none}}</style>
<g clip-path="url(#c)"><rect width="640" height="200" fill="#edf1fd"/><g filter="url(#b)"><circle cx="50" cy="10" r="100" fill="#b4ebd3"/><circle cx="600" cy="200" r="120" fill="#9ed4ff"/><circle cx="480" cy="0" r="75" fill="#c8b5ff"/></g></g>
<rect x="10" y="10" width="620" height="180" rx="22" fill="#fff" fill-opacity=".62" stroke="#fff" stroke-width="2"/>
${cover}
<g clip-path="url(#t)"><text x="196" y="60" font-size="18" font-weight="700" fill="#48537c">${esc(status)}</text>
<text x="196" y="102" font-size="27" font-weight="800" fill="#222b4d">${esc(cut(title, 28))}</text>
<text x="196" y="136" font-size="20" fill="#48537c">${esc(cut(artist, 38))}</text></g>
${bars}
</svg>`;
}

module.exports = async (req, res) => {
  const url = new URL(req.url, `https://${req.headers.host}`);
  const redirect_uri = `https://${req.headers.host}/api/spotify`;
  const saved = process.env.SPOTIFY_REFRESH_TOKEN;
  const send = (info) => {
    res.setHeader('Content-Type', 'image/svg+xml; charset=utf-8');
    res.setHeader('Cache-Control', 'public, max-age=0, s-maxage=30');
    res.status(200).send(card(info));
  };

  try {
    if (url.searchParams.has('login')) {
      const q = new URLSearchParams({ response_type: 'code', client_id: process.env.SPOTIFY_CLIENT_ID, scope: SCOPES, redirect_uri });
      return res.redirect(302, 'https://accounts.spotify.com/authorize?' + q);
    }
    const code = url.searchParams.get('code');
    if (code) {
      const t = await getToken({ grant_type: 'authorization_code', code, redirect_uri });
      res.setHeader('Content-Type', 'text/plain; charset=utf-8');
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).send(t.refresh_token
        ? `Save this in Vercel as SPOTIFY_REFRESH_TOKEN, then redeploy:\n\n${t.refresh_token}`
        : `Login failed: ${t.error_description || t.error}`);
    }
    if (!saved) return send({ status: 'Almost there', title: 'Spotify not connected yet', artist: 'Finish the steps in SETUP.md' });

    const t = await getToken({ grant_type: 'refresh_token', refresh_token: saved });
    if (!t.access_token) return send({ status: 'Login expired', title: 'Time to log in again', artist: 'Open /api/spotify?login' });

    const now = await player('currently-playing', t.access_token);
    const live = Boolean(now && now.is_playing && now.item);
    const track = live ? now.item : (await player('recently-played?limit=1', t.access_token))?.items?.[0]?.track;

    if (url.searchParams.has('open')) return res.redirect(302, track?.external_urls?.spotify || PROFILE);
    if (!track) return send({ status: 'Quiet for now', title: 'No recent songs', artist: '' });

    const image = track.album?.images?.[1] || track.album?.images?.[0];
    let art = '';
    if (image) {
      const r = await fetch(image.url);
      if (r.ok) art = 'data:image/jpeg;base64,' + Buffer.from(await r.arrayBuffer()).toString('base64');
    }
    send({ status: live ? 'Now playing' : 'Last played', title: track.name, artist: track.artists.map((a) => a.name).join(', '), art, live });
  } catch (error) {
    console.error(error);
    send({ status: 'Taking a break', title: "Couldn't reach Spotify", artist: 'Try again in a minute' });
  }
};
