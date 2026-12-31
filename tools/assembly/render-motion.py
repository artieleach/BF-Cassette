"""Render a deterministic MP4 using the viewer's WebGL scene and tracking marks."""
import argparse
import base64
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parents[2]/'docs/assembly'
cli = argparse.ArgumentParser()
cli.add_argument('--viewer', type=Path, default=out/'Turing-01.html')
cli.add_argument('--output', type=Path)
cli.add_argument('--fps', type=int, default=24)
cli.add_argument('--preview', type=Path, help='Also save the first annotated forward frame as a JPEG')
cli.add_argument('--rollers', action='store_true', help='Render synchronized close-ups at half speed')
args = cli.parse_args()
if args.output is None:
    args.output = out/('Roller-reversal.mp4' if args.rollers else 'Tape-motion.mp4')
duration = 8 if args.rollers else 18
errors = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(args=['--enable-unsafe-swiftshader', '--use-angle=swiftshader'])
    page = browser.new_page(viewport={'width':1280, 'height':800}, offline=True)
    page.on('pageerror', lambda error: errors.append(error))
    page.goto(args.viewer.resolve().as_uri()+'#film')
    page.wait_for_function('typeof window.motionFrame === "function"', timeout=30000)
    fps = args.fps
    encode = ['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),
              '-vcodec','mjpeg','-i','pipe:0','-an','-c:v','libx264','-crf','16',
              '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709',
              '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
              '-pix_fmt','yuv420p','-movflags','+faststart',str(args.output)]
    with subprocess.Popen(encode,stdin=subprocess.PIPE) as video:
        for frame in range(duration*fps):
            t = 7 + frame/(fps*2) if args.rollers else frame/fps
            data = page.evaluate('([time,pair]) => window.motionFrame(time,pair)',[t,args.rollers])
            if errors:
                raise errors[0]
            jpeg = base64.b64decode(data)
            video.stdin.write(jpeg)
            if args.preview and frame == 2:
                args.preview.write_bytes(base64.b64decode(page.evaluate('pair=>window.motionFrame(pair?10.5:1.5,pair)',args.rollers)))
            if frame % fps == 0:
                print('Frame',frame,'of',duration*fps,flush=True)
    if video.returncode:
        raise SystemExit(video.returncode)
    browser.close()
