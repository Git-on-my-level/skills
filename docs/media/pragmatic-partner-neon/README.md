# pragmatic-partner-neon · explainer source

One silent, deterministic SVG timeline for the v1.1.0 rollout example. Four assumptions are tested against the same three-week plan before two agents race through one illustrative hour. The numbers illustrate a decision pattern. The clip makes no performance or benchmark claims.

## Render

Run from this directory with Node.js, Chrome or Chromium, and FFmpeg with libx264. The reference render used Node 22, Puppeteer Core 23.11.1, Chrome on macOS, Helvetica Neue and Menlo. Set `CHROME` to the browser executable if it is outside the default location. The icons are bundled, so the page makes no network requests.

```sh
set -eu
work=$(mktemp -d)
npm install --prefix "$work" --no-audit --no-fund --no-save puppeteer-core@23.11.1
export NODE_PATH="$work/node_modules"
SPEED=1 node capture.js social 1920 1080 30 "$work/frames-social"
sh encode.sh mp4 "$work/frames-social" 30 pragmatic-partner-neon-social-1080p.mp4
SPEED=1.25 node capture.js readme 800 450 12 "$work/frames-readme"
sh encode.sh gif "$work/frames-readme" 12 pragmatic-partner-neon-readme.gif
```

The 30-second master has 900 frames. The 24-second loop samples the same timeline 288 times. The final install card holds still for 131 frames (4.37 seconds) in the master and 42 frames (3.5 seconds) in the loop. GIF delays use whole centiseconds, so 12 fps alternates 80 ms and 90 ms delays. Verify the effective rate with the frame count divided by duration.

## Inspect

Open `anim.html?t=16.74` in Chrome to see the collapsed plan. Change the time to inspect another frame. From the same shell, the following commands produce the review sheets and report stream metadata.

```sh
node capture.js readme 800 450 12 "$work/keys" 0.8,1.42,2.6,4.9,6.7,8.37,8.98,9.37,10.64,11.17,12.36,12.86,13.15,14.42,15.12,15.53,16.74,18.38,19.48,20.62,21.68,22.42,23.25,24.75,25.24,25.56,26.6,29.96
node - "$work/keys" <<'JS'
const fs = require('fs')
process.chdir(process.argv[2])
const time = f => Number(f.slice(4,-4).replace('_','.'))
fs.readdirSync('.').filter(f => f.startsWith('key-')).sort((a,b) => time(a)-time(b))
  .forEach((f,i) => fs.copyFileSync(f, 'o' + String(i).padStart(3,'0') + '.png'))
JS
ffmpeg -v error -y -i "$work/keys/o%03d.png" -vf 'scale=640:-1,tile=4x7' -frames:v 1 sheet-keyframes.png
ffmpeg -v error -y -i pragmatic-partner-neon-social-1080p.mp4 -vf 'select=eq(n\,21)+eq(n\,51)+eq(n\,99)+eq(n\,144)+eq(n\,193)+eq(n\,245)+eq(n\,271)+eq(n\,318)+eq(n\,372)+eq(n\,394)+eq(n\,433)+eq(n\,466)+eq(n\,494)+eq(n\,550)+eq(n\,588)+eq(n\,618)+eq(n\,652)+eq(n\,670)+eq(n\,703)+eq(n\,741)+eq(n\,758)+eq(n\,773)+eq(n\,830)+eq(n\,899),scale=640:360,tile=4x6' -frames:v 1 sheet-mp4-check.png
for f in pragmatic-partner-neon-social-1080p.mp4 pragmatic-partner-neon-readme.gif
do
  ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames:format=duration,size "$f"
done
```

Keep `anim.html`, `logos.js`, `capture.js`, `encode.sh`, this README and the GIF together under `docs/media/pragmatic-partner-neon/`. The MP4 and contact sheets are review or distribution files. Keep the temporary frame directories and dependencies out of Git.

## Credits

The Codex, OpenAI and Claude marks in `logos.js` come from [Lobe Icons](https://github.com/lobehub/lobe-icons), package `@lobehub/icons-static-svg@1.107.0` (`codex.svg`, `openai.svg`, `claude-color.svg`). The OpenAI mark accompanies the GPT-6.3 Astra label. Product marks belong to their respective owners and indicate compatibility only.

MIT License

Copyright (c) 2023 LobeHub

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
