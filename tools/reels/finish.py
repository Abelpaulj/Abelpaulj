# finish.py <silent.mp4> <narration.srt> <narration.wav> <out.mp4> [--keep-audio] [--overlays overlays.json] [--nocaps]
# Burns brand captions (cream chip, navy text) inside the Reel safe zone (x 90..950, y 240..1470), mixes the
# narration (already -14 LUFS) over any paper/foley bed at -18 dB under it, and trims to the narration + tail.
import json, subprocess, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chunks import chunks, read_srt
a = sys.argv; vid, srt, wav, out = a[1:5]
keep = '--keep-audio' in a; nocaps = '--nocaps' in a
ov = json.load(open(a[a.index('--overlays') + 1])) if '--overlays' in a else []
cues = read_srt(srt); dur = cues[-1][1] + 1.2
def t(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h}:{m:02d}:{s:05.2f}'
ass = ['[Script Info]', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 # BGR colours: navy text 1f2a44 -> &H442A1F, cream box f6efe0 -> &HE0EFF6
 'Style: Cap,DejaVu Sans,50,&H00442A1F,&H00442A1F,&H10E0EFF6,&H50000000,1,0,0,0,100,100,0,0,3,14,0,2,110,130,470,1',
 'Style: Head,DejaVu Serif,70,&H003AA3E2,&H003AA3E2,&H00442A1F,&H00000000,1,0,0,0,100,100,0,0,3,18,0,8,110,130,300,1',
 '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
if not nocaps:
    for s, e, txt in chunks(cues, 30):
        ass.append(f'Dialogue: 0,{t(s)},{t(e)},Cap,,0,0,0,,{{\\fad(60,60)}}{txt}')
for o in ov:
    ass.append(f'Dialogue: 1,{t(o[0])},{t(o[1])},Head,,0,0,0,,{{\\fad(120,120)}}{o[2]}')
open(out + '.ass', 'w').write('\n'.join(ass) + '\n')
if keep:
    af = f'[1:a]volume=0dB[n];[0:a]volume=10dB,apad[b];[n][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]'
else:
    af = f'[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]'
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-filter_complex',
       f'[0:v]tpad=stop_mode=clone:stop_duration=3,ass={out}.ass,format=yuv420p[v];' + af,
       '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}', '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print('wrote', out, round(dur, 2), 's')
