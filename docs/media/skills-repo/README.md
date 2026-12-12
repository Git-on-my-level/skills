# Portable agent skills

A silent, 16:9 explainer for [Git-on-my-level/skills](https://github.com/Git-on-my-level/skills). The folded sheet carries one lesson from a repeated prompt into the catalog, through five agents and into three examples. The installer is an illustration of the interactive selection flow. No command runs inside the animation.

Open `anim.html?t=11.5` in Chrome to inspect a frame. The document draws a still on load. Call `render(seconds)` to seek and `DURATION()` to read the timeline length. Fonts and marks load locally.

## Render

Use Node.js 22, npm, Chrome or Chromium, and FFmpeg with libx264 and ffprobe. Run these commands in this directory. Set `CHROME` to the browser executable if the default Chrome location differs on your system. Use fresh frame directories on each run. The encoder replaces existing output files.

```sh
npm ci --ignore-scripts --no-audit --no-fund
node capture.js social 1920 1080 30 frames-social
./encode.sh mp4 frames-social 30 skills-repo-social-1080p.mp4
SPEED=1.25 node capture.js readme 800 450 12 frames-readme
./encode.sh gif frames-readme 12 skills-repo-readme.gif
```

The social cut is 825 frames over 27.5 seconds with H.264, yuv420p, CRF 18 and faststart. The looping GIF samples the same timeline at 1.25× for 264 frames over 22 seconds. GIF delays alternate between 8 and 9 centiseconds to average 12 frames per second. The end card holds for 4.5 seconds in the MP4 and about 3.6 seconds in the GIF.

## Inspect

```sh
node capture.js readme 800 450 12 keys 0.9,1.72,3.95,4.74,6.1,7.88,8.77,9.96,11.5,12.64,13.48,14.93,16.35,17.5,19.72,20.53,21.74,22.52,22.92,27.4
./contact-sheet.sh keys sheet-keyframes.png 4
ffmpeg -hide_banner -loglevel error -y -i skills-repo-social-1080p.mp4 \
  -vf "select='eq(n,25)+eq(n,62)+eq(n,122)+eq(n,175)+eq(n,234)+eq(n,263)+eq(n,306)+eq(n,345)+eq(n,366)+eq(n,380)+eq(n,433)+eq(n,487)+eq(n,523)+eq(n,587)+eq(n,617)+eq(n,649)+eq(n,677)+eq(n,688)+eq(n,703)+eq(n,824)',scale=640:-1,tile=4x5" \
  -frames:v 1 sheet-mp4-check.png
for file in skills-repo-social-1080p.mp4 skills-repo-readme.gif
do
  ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames:format=duration,size "$file"
done
```

Review both sheets at full size. Keep the MP4, review sheets, generated frames and dependencies out of Git. Use the GIF below the repository title.

```html
<img src="docs/media/skills-repo/skills-repo-readme.gif" width="800"
     alt="Turn recurring coding-agent mistakes into reusable skills, install them across five agents and see three examples.">
```

## Content and credits

The [catalog](https://github.com/Git-on-my-level/skills/blob/main/CATALOG.json) supplies the 17 skills. The four groups contain 1, 7, 5 and 4 entries. “Agent Ops” and “Companion Tools” are shortened display names. The three examples use `pragmatic-partner-neon`, `fix-class-sweep` and `avo-lite`. The repeated prompt count is illustrative.

The capture, encoding and contact sheet utilities are adapted from the HTML motion explainer toolkit. The timeline and diagrams are original. [Manrope](fonts/OFL-Manrope.txt) and [IBM Plex Mono](fonts/OFL-Plex-Mono.txt) use the SIL Open Font License 1.1. The bundled Latin WOFF2 files come from Fontsource 5.3.2.

The monochrome marks in `logos.js` come from [Lobe Icons](https://github.com/lobehub/lobe-icons), package `@lobehub/icons-static-svg@1.107.0`. The originals are `claudecode.svg`, `codex.svg`, `cursor.svg`, `hermesagent.svg` and `antigravity.svg`. These marks identify supported tools. Their respective owners retain all trademark rights.

### Lobe Icons license

```text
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

```
