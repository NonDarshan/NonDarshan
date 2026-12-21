# Setup

## 1. Upload
Put everything from this folder into your `NonDarshan/NonDarshan` repo.
The `.github` folder is hidden on many computers. If it doesn't upload, use **Add file > Create new file**, name it `.github/workflows/stats.yml` and paste the contents in.

## 2. Stats
Open the **Actions** tab, pick **Update trainer stats**, then **Run workflow**. After that it runs every morning.

## 3. Live Spotify card
1. On vercel.com, import the same repo and deploy. Note your address, for example `yourname.vercel.app`.
2. On developer.spotify.com/dashboard, create an app with **Web API** selected. Set the redirect URI to `https://YOUR-ADDRESS/api/spotify`.
3. In Vercel, under **Settings > Environment Variables**, add `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`. Redeploy.
4. Open `https://YOUR-ADDRESS/api/spotify?login`, approve, and copy the token. If Spotify refuses, add your own account under the app's **User Management** tab.
5. Add it in Vercel as `SPOTIFY_REFRESH_TOKEN`. Redeploy.
6. In `README.md`, replace the now-playing line with:

```html
<p align="center"><a href="https://YOUR-ADDRESS/api/spotify?open"><img src="https://YOUR-ADDRESS/api/spotify" width="640" alt="What I am listening to on Spotify"></a></p>
```

Never put the secret or token in the repo.

## Every 6 months
Spotify expires the login. When the card says "Time to log in again", repeat steps 4 and 5.

## Changing text
Edit `scripts/cards.py`, then run `python3 scripts/cards.py` and upload the `assets` folder. This resets the stats card, so run the stats workflow again.
