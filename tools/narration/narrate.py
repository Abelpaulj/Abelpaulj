#!/usr/bin/env python3
"""Narrate a script in the channel owner's cloned voice, CPU only, no human step.

TTS:    Chatterbox-Turbo (Resemble AI, MIT), official ONNX export, onnxruntime CPU.
Check:  every line is transcribed with Whisper small.en (sherpa-onnx); lines whose
        transcript doesn't match are re-generated (sampled) up to --retakes times and
        the best take is kept.
Post:   silence capping, lead-in/tail, ffmpeg mastering chain to -14 LUFS, 48 kHz mono.

Usage: narrate.py SCRIPT.txt REF.wav OUT_DIR [--retakes 3] [--threads N]
SCRIPT: plain text. One sentence per line is best; paragraphs are split on . ! ? :
REF:    15 s clean clip of the speaker's own voice. Never commit it (public repo).
"""
import argparse, json, os, re, subprocess, sys, tarfile, time, urllib.request
import numpy as np, soundfile as sf, librosa, onnxruntime as ort, jiwer

SR = 24000
START, STOP, SIL = 6561, 6562, 4299
MID = "ResembleAI/chatterbox-turbo-ONNX"
REV = "d21799bd0354adb85e348b8a0442a8405110a2cf"   # pinned model commit (MIT)
WHISPER_URL = ("https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/"
               "sherpa-onnx-whisper-small.en.tar.bz2")
CACHE = os.path.expanduser(os.environ.get("NARRATION_CACHE", "~/.cache/narration"))

# ---------------- text ----------------
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()

def num_words(n: int) -> str:
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    for div, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= div:
            q, r = divmod(n, div)
            return num_words(q) + " " + name + ("" if r == 0 else " " + num_words(r))

def spell_numbers(t: str) -> str:
    """Script rule: numbers and symbols as words. Catches what the writer missed."""
    t = re.sub(r"\$(\d[\d,]*)", lambda m: m.group(1) + " dollars", t)
    t = re.sub(r"€(\d[\d,]*)", lambda m: m.group(1) + " euros", t)
    t = re.sub(r"(\d+)%", r"\1 percent", t)
    t = t.replace("&", " and ")
    return re.sub(r"\d[\d,]*", lambda m: num_words(int(m.group(0).replace(",", ""))), t)

def split_lines(text: str):
    out = []
    for para in text.splitlines():
        para = para.strip()
        if para:
            out += [s.strip() for s in re.split(r"(?<=[.!?:])\s+", para) if s.strip()]
    return out

def norm_words(t: str):
    t = spell_numbers(t.lower()).replace("-", " ")
    t = re.sub(r"\b(take out)\b", "takeout", t)
    t = t.replace("cancelling", "canceling")
    return re.sub(r"[^a-z' ]", " ", t).split()

# ---------------- models ----------------
def hf_file(path):
    from huggingface_hub import hf_hub_download
    return hf_hub_download(MID, filename=path, revision=REV)

class Chatterbox:
    def __init__(self, ref_wav, threads):
        from transformers import AutoTokenizer
        so = ort.SessionOptions(); so.intra_op_num_threads = threads
        def sess(name):
            g = hf_file(f"onnx/{name}.onnx"); hf_file(f"onnx/{name}.onnx_data")
            return ort.InferenceSession(g, so, providers=["CPUExecutionProvider"])
        self.enc, self.emb = sess("speech_encoder"), sess("embed_tokens")
        self.lm, self.dec = sess("language_model"), sess("conditional_decoder")
        self.tok = AutoTokenizer.from_pretrained(MID, revision=REV)
        a, _ = librosa.load(ref_wav, sr=SR)
        self.cond, self.ptok, self.spk, self.feat = self.enc.run(None, {"audio_values": a[None].astype(np.float32)})
        self.kvin = [i for i in self.lm.get_inputs() if "past_key_values" in i.name]

    def generate(self, text, temperature=0.0, top_p=0.9, seed=0, rep_penalty=1.2):
        rng = np.random.default_rng(seed)
        ids = self.tok(text, return_tensors="np")["input_ids"].astype(np.int64)
        x = np.concatenate((self.cond, self.emb.run(None, {"input_ids": ids})[0]), 1)
        L = x.shape[1]
        kv = {i.name: np.zeros([1, 16, 0, 64], np.float16 if i.type == "tensor(float16)" else np.float32) for i in self.kvin}
        am = np.ones((1, L), np.int64); pos = np.arange(L, dtype=np.int64)[None]; g = [START]
        max_tokens = 60 + 25 * len(text.split())          # runaway guard (~25 tokens/s, ~2.5 words/s)
        for _ in range(max_tokens):
            lo, *pr = self.lm.run(None, dict(inputs_embeds=x, attention_mask=am, position_ids=pos, **kv))
            lo = lo[0, -1, :].astype(np.float64)
            p = np.array(g); s = lo[p]; lo[p] = np.where(s < 0, s * rep_penalty, s / rep_penalty)
            if temperature <= 0:
                t = int(lo.argmax())
            else:
                z = (lo - lo.max()) / temperature; pr_ = np.exp(z); pr_ /= pr_.sum()
                order = np.argsort(-pr_); c = np.cumsum(pr_[order]); keep = order[: int(np.searchsorted(c, top_p)) + 1]
                q = pr_[keep] / pr_[keep].sum(); t = int(rng.choice(keep, p=q))
            g.append(t)
            if t == STOP: break
            x = self.emb.run(None, {"input_ids": np.array([[t]], np.int64)})[0]
            am = np.concatenate([am, np.ones((1, 1), np.int64)], 1); pos = pos[:, -1:] + 1
            for j, k in enumerate(kv): kv[k] = pr[j]
        st = np.array([[t for t in g[1:] if t != STOP]], np.int64)
        st = np.concatenate([self.ptok, st, np.full((1, 3), SIL, np.int64)], 1)
        w = self.dec.run(None, dict(speech_tokens=st, speaker_embeddings=self.spk, speaker_features=self.feat))[0]
        return w.squeeze(0).astype(np.float32)

class Whisper:
    def __init__(self, threads):
        import sherpa_onnx
        d = os.path.join(CACHE, "sherpa-onnx-whisper-small.en")
        if not os.path.isdir(d):
            os.makedirs(CACHE, exist_ok=True)
            tb = os.path.join(CACHE, "whisper.tar.bz2")
            urllib.request.urlretrieve(WHISPER_URL, tb)
            with tarfile.open(tb) as t: t.extractall(CACHE, filter="data")
            os.remove(tb)
        self.rec = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=f"{d}/small.en-encoder.int8.onnx", decoder=f"{d}/small.en-decoder.int8.onnx",
            tokens=f"{d}/small.en-tokens.txt", num_threads=threads)

    def __call__(self, w):
        st = self.rec.create_stream(); st.accept_waveform(16000, librosa.resample(w, orig_sr=SR, target_sr=16000))
        self.rec.decode_stream(st); return st.result.text.strip()

# ---------------- audio post ----------------
def trim(w, db=-40):
    f = int(0.01 * SR); e = np.array([np.sqrt(np.mean(w[i:i+f]**2)) + 1e-9 for i in range(0, max(1, len(w) - f), f)])
    on = np.where(20 * np.log10(e) > db)[0]
    if len(on) == 0: return w
    return w[max(0, on[0] * f - int(0.02 * SR)): min(len(w), (on[-1] + 1) * f + int(0.05 * SR))]

def cap_silences(w, max_s=0.22, to_s=0.18, db=-42):
    f = int(0.01 * SR); n = len(w) // f
    quiet = np.array([20 * np.log10(np.sqrt(np.mean(w[i*f:(i+1)*f]**2)) + 1e-9) < db for i in range(n)])
    out, i, fade = [], 0, int(0.015 * SR)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]: j += 1
        seg = w[i*f:j*f]
        if quiet[i] and (j - i) * 0.01 > max_s:
            k = int(to_s * SR) // 2
            a, b = seg[:k].copy(), seg[-k:].copy()
            a[-fade:] *= np.linspace(1, 0, fade); b[:fade] *= np.linspace(0, 1, fade)
            seg = np.concatenate([a, b])
        out.append(seg); i = j
    return np.concatenate(out + [w[n*f:]])

MASTER = ("highpass=f=75,equalizer=f=180:t=q:w=1:g=1.8,equalizer=f=3200:t=q:w=1:g=2.2,"
          "equalizer=f=8500:t=q:w=1:g=1.2,acompressor=threshold=-18dB:ratio=2.4:attack=8:release=70:makeup=2,"
          "loudnorm=I=-14:TP=-1.5:LRA=7")

def srt_time(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int(round((r % 1) * 1000)):03d}"

# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("ref"); ap.add_argument("out")
    ap.add_argument("--retakes", type=int, default=3)
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    ap.add_argument("--pause", type=float, default=0.22)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lines = split_lines(open(a.script, encoding="utf-8").read())
    t0 = time.time()
    tts, asr = Chatterbox(a.ref, a.threads), Whisper(a.threads)
    print(f"models loaded in {time.time()-t0:.0f}s, {len(lines)} lines", flush=True)
    t1 = time.time(); takes_total = 0; report = []; clips = []
    for i, raw in enumerate(lines):
        spoken = spell_numbers(raw); ref = " ".join(norm_words(spoken)); best = None
        for k in range(a.retakes + 1):
            w = trim(tts.generate(spoken, temperature=0.0 if k == 0 else 0.7, seed=1000 * i + k))
            takes_total += 1
            hyp = asr(w); err = jiwer.wer(ref, " ".join(norm_words(hyp)) or "_")
            dur = len(w) / SR; rate = len(ref.split()) / max(dur, 0.1)
            if not 1.2 <= rate <= 4.5: err += 1.0            # garbled or runaway take
            if best is None or err < best[0]: best = (err, w, hyp, k)
            if err == 0: break
        err, w, hyp, k = best
        clips.append(w)
        report.append({"line": i + 1, "text": spoken, "heard": hyp, "wer": round(err, 3), "takes": k + 1})
        print(f"[{i+1}/{len(lines)}] wer={err:.2f} take={k+1}  {spoken[:60]}", flush=True)
    gen_s = time.time() - t1

    gap = np.zeros(int(a.pause * SR), np.float32); parts = [np.zeros(int(0.08 * SR), np.float32)]; cues = []
    pos = len(parts[0]) / SR
    for w, r in zip(clips, report):
        w = cap_silences(w); cues.append((pos, pos + len(w) / SR, r["text"]))
        parts += [w, gap]; pos += (len(w) + len(gap)) / SR
    parts[-1] = np.zeros(int(0.45 * SR), np.float32)
    raw_wav = os.path.join(a.out, "narration_raw.wav"); sf.write(raw_wav, np.concatenate(parts), SR)
    final = os.path.join(a.out, "narration.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw_wav, "-af", MASTER,
                    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", final], check=True)
    with open(os.path.join(a.out, "narration.srt"), "w") as f:
        for n, (s, e, t) in enumerate(cues, 1): f.write(f"{n}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n\n")
    total = jiwer.wer([" ".join(norm_words(r["text"])) for r in report], [" ".join(norm_words(r["heard"])) or "_" for r in report])
    audio_s = pos + 0.45
    summary = {"lines": len(lines), "audio_seconds": round(audio_s, 1), "compute_seconds": round(gen_s, 1),
               "rtf": round(gen_s / audio_s, 2), "takes": takes_total, "whisper_wer": round(total, 4),
               "lines_still_mismatched": sum(r["wer"] > 0 for r in report)}
    json.dump({"summary": summary, "lines": report}, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps(summary))

if __name__ == "__main__":
    main()
