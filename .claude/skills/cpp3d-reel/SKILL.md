---
name: cpp3d-reel
description: Make a Money Psychology Reel where Claude writes every frame as C++ (petergpt/cpp-3d-styles, pinned, 630 recipes), narrated in the owner's cloned voice. Use for 3D data, objects and materials.
---
# C++ 3D reel

Upstream: petergpt/cpp-3d-styles @ 839fc73 (MIT) in `third_party/cpp-3d-styles`. Find a look with
`python3 -I skills/code-to-video-cpp/scripts/styles.py find "<material, light, movement>"`, then `show <id>` and `code <id>`.

## Channel rules
- Build and run C++ only inside a no-network sandbox: `unshare -rn ./render ...` locally in CI, or the CI runner itself.
  Recipes' `run.sh` compile and execute code: read them before running.
- Portrait: write your own `main(w, h, first, count, frames)` (see `tools/reels/examples/cpp3d-compound/compound.cpp`);
  the upstream `render.py` is 16:9 only.
- `lens()` takes world Y as its up reference and Z is height: keep the camera's x offset at 0 to avoid roll.
- Data on screen must be computed in code from the script's numbers (the example computes the 7 % annuity).

## Steps
```sh
SRC=third_party/cpp-3d-styles/skills/code-to-video-cpp/library/source/107
clang++ -std=c++20 -O3 -ffp-contract=fast -fno-math-errno -I $SRC tools/reels/examples/cpp3d-compound/compound.cpp -o render
unshare -rn ./render 1080 1920 0 504 504 | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1920 -framerate 24 -i - -c:v libx264 -crf 17 -pix_fmt yuv420p silent.mp4
python tools/reels/finish.py silent.mp4 narration.srt narration.wav reel.mp4 --overlays tools/reels/examples/cpp3d-compound/overlays.json
```
About 1 s per 1080x1920 frame on one core: 8 minutes for 20 s.

## Known limits
- No text rendering in the engine: numbers and labels go on as `finish.py` overlays.
- Recipes are dense, terse C++; adapting one means rewriting its `scene()`, not tweaking parameters.
