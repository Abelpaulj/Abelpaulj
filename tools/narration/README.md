# Own-voice narration (CPU, fully automatic)

`narrate.py` turns a script into narration in the channel owner's cloned voice, inside GitHub Actions, with no human step.

| Step | Tool | License |
|---|---|---|
| Voice clone TTS | Chatterbox-Turbo, official ONNX export by Resemble AI (`ResembleAI/chatterbox-turbo-ONNX`, pinned commit) on onnxruntime CPU | MIT |
| Self-check | Whisper small.en via sherpa-onnx (GitHub release) | MIT / Apache-2.0 |
| Mastering | ffmpeg: highpass 75, EQ, 2.4:1 compressor, loudnorm -14 LUFS, 48 kHz mono | LGPL |

Each sentence is generated, transcribed by Whisper and compared with the script. A mismatch triggers up to `--retakes` sampled retakes; the best take wins. `report.json` lists every line, what Whisper heard, and how many takes it needed.

Measured on 4 CPU cores (2026-12-18): a 69 s sample took 195 s including retakes and Whisper (real-time factor about 2.8), so a 10-minute script takes about 30 minutes. Whisper word error after retakes 0.5%; speaker similarity to the owner's clip 0.81 (WeSpeaker) / 0.86 (3D-Speaker).

## Secrets (repo Settings → Secrets and variables → Actions)
- `DRIVE_CLIENT_ID`, `DRIVE_CLIENT_SECRET`, `DRIVE_REFRESH_TOKEN`: OAuth refresh token with `drive.readonly` + `drive.file`.
- `VOICE_REF_FILE_ID`: Drive id of the 15 s clean reference clip (`user_ref_15s_clean.wav`).
- `NARRATION_DRIVE_FOLDER_ID`: Drive folder that receives `narration.wav`, `.srt`, `report.json`.

The repository is public: never commit the reference clip or any narration, and don't use `upload-artifact` for them.

## Script rules
One short sentence per line. Numbers and symbols are spelled out automatically (`$80` → "eighty dollars"), but writing them as words is safer.
