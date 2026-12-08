# `pragmatic-partner-neon` Explainer Media

Deterministic HTML/SVG animation source for the `pragmatic-partner-neon` README GIF and X 1080p MP4.

## Re-rendering After Edits

Requires Node, Google Chrome (or Chromium), and `ffmpeg` with `libx264`.

```bash
cd docs/media/pragmatic-partner-neon
mkdir -p /tmp/skills-render/capture
cp capture.js /tmp/skills-render/capture/
cd /tmp/skills-render/capture && npm init -y >/dev/null && PUPPETEER_SKIP_DOWNLOAD=1 npm i puppeteer-core@23

# 1. Capture & encode 16:9 1080p MP4 (keep out of Git; upload directly to X)
ANIM="$OLDPWD/anim.html" node capture.js social 1920 1080 30 /tmp/skills-render/frames-x
"$OLDPWD/encode.sh" mp4 /tmp/skills-render/frames-x 30 /tmp/skills-render/pragmatic-partner-neon-x-1080p.mp4

# 2. Capture & encode README GIF (1.25x speed, 800x450 @ 12fps)
ANIM="$OLDPWD/anim.html" SPEED=1.25 node capture.js readme 800 450 12 /tmp/skills-render/frames-gif
"$OLDPWD/encode.sh" gif /tmp/skills-render/frames-gif 12 "$OLDPWD/pragmatic-partner-neon-readme.gif"

rm -rf /tmp/skills-render
```

## Attribution

Product marks in `logos.js` are sourced from [Lobe Icons](https://github.com/lobehub/lobe-icons) (MIT) and depict tool compatibility only. Trademarks belong to their respective owners.
