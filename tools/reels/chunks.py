# split SRT cues into caption chunks of at most N chars, timed by character share
def chunks(cues, n=40):
    out = []
    for a, b, text in cues:
        words, parts, cur = text.split(), [], ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > n: parts.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        parts.append(cur)
        tot = sum(len(p) for p in parts); t = a
        for p in parts:
            d = (b - a) * len(p) / tot; out.append([round(t, 2), round(t + d, 2), p]); t += d
    return out
def read_srt(path):
    cues = []
    for blk in open(path).read().strip().split('\n\n'):
        l = blk.split('\n'); a, b = l[1].split(' --> ')
        ts = lambda x: int(x[:2])*3600 + int(x[3:5])*60 + float(x[6:].replace(',', '.'))
        cues.append([ts(a), ts(b), ' '.join(l[2:])])
    return cues
