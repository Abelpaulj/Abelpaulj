# pxrec.py <url> <out.mp4> <seconds> [fps]: frame-stepped capture of a pixelcore page via its window.__px contract
import base64, subprocess, sys, time
from playwright.sync_api import sync_playwright
url, out, secs = sys.argv[1], sys.argv[2], float(sys.argv[3]); fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
n = round(secs * fps); ticks = 60 // fps
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-', '-r', '30',
    '-vf', 'scale=1080:1920:flags=neighbor', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 360, 'height': 640})
    pg.on('console', lambda m: None); pg.goto(url); print('loaded', flush=True); pg.wait_for_function('window.__px && window.__px.ready === true', timeout=120000)
    pg.evaluate('window.__px.time(0)'); t0 = time.time()
    for i in range(n):
        if i: pg.evaluate(f'window.__px.step({ticks})')
        d = pg.evaluate("window.__px.capture('final', 1)")
        ff.stdin.write(base64.b64decode(d.split(',', 1)[1]))
        if i == 9: print('10 frames in', round(time.time() - t0, 1), 's', flush=True)
    b.close()
ff.stdin.close(); ff.wait(); print('wrote', out, n, 'frames in', round(time.time() - t0), 's')
