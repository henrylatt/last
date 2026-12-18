# LAST explainer video (silent, narration-ready)

Original ManimGL animation, about 2:00, 1920x1080, 30 fps, no audio. The author records the
voiceover from `cues.md` and it is muxed on afterwards. No synthetic voice, no music.

Sources (read at render time, nothing typed by hand):

- `../assets/cases.json` and `../assets/frames/*.webp`: real SEM-FASTGym frames and the
  verified case-a events (paid-scan counter = `charged`, path = `acquired`, best frame =
  `steer_lmin_log`). Frames with `recorded: false` are labelled "simulator-rendered margin frame".
- `../figures/figure-data.json`: bar values (`primary_arms`, cap 25, `exact_volume_percent`,
  `mean_scans`) and paired results (`paired["25:L+E+F:L+E"]`, `paired["25:L+E+F:history"]`).

Rendered media stay outside the repository, in an output folder called `$OUT` below.

## Environment

Tested on Windows with Git Bash. Use an isolated venv (Python 3.12, manimgl 1.7.2;
`setuptools<81` is needed for `pkg_resources`). No LaTeX is required; all text uses
`Text` with the Segoe UI font.

```sh
export PATH=$TOOLS/bin:$PATH                  # ffmpeg (for example copied from imageio-ffmpeg)
MANIM=$VENV/Scripts/manimgl.exe
CFG=$TOOLS/custom_config.yml                  # cache dir, background, ffmpeg path
OUT=$TOOLS/video                              # rendered media, outside the repository
cd presentation/video
```

`custom_config.yml` contains only:

```yaml
directories:
  cache: "<TOOLS>/cache"
  base: "<OUT>"
camera:
  background_color: "#0f1115"
file_writer:
  ffmpeg_bin: "<TOOLS>/bin/ffmpeg.exe"
text:
  font: "Segoe UI"
```

## Render

One scene (writes `$OUT/scenes/<Scene>.mp4`; default resolution 1920x1080 at 30 fps):

```sh
$MANIM last_video.py S3LearnedSearch -w --config_file $CFG --video_dir $OUT/scenes
```

Add `-r 1280x720` for a faster preview. Always pass `-w`: without it ManimGL opens an
interactive window and waits.

All six scenes, then the full silent cut:

```sh
for s in S1Micrograph S2Lattice S3LearnedSearch S4StoppingRule S5Results S6MatchedAndClose; do
  $MANIM last_video.py $s -w --config_file $CFG --video_dir $OUT/scenes
done
( cd $OUT/scenes && printf "file '%s.mp4'\n" S1Micrograph S2Lattice S3LearnedSearch \
    S4StoppingRule S5Results S6MatchedAndClose > concat.txt \
  && ffmpeg -y -f concat -safe 0 -i concat.txt -c copy ../last-silent-1080p.mp4 )
ffmpeg -i $OUT/last-silent-1080p.mp4 2>&1 | grep Duration
```

QA stills: `ffmpeg -ss 30 -i $OUT/last-silent-1080p.mp4 -frames:v 1 $OUT/qa/t030.png`.

## Add the voiceover

Record against `cues.md` (one WAV or M4A for the whole cut, starting at 0:00), then:

```sh
ffmpeg -i $OUT/last-silent-1080p.mp4 -i voice.wav -c:v copy -c:a aac -b:a 192k -shortest $OUT/last-narrated.mp4
```

`-shortest` ends the file with the shorter stream, so a voice track shorter than 2:00.13
trims the picture; in that case drop `-shortest` (the end stays silent). If the voice runs
longer than the picture, drop `-shortest` and either retime the scenes
(below) or pad the picture's last frame:
`ffmpeg -i last-silent-1080p.mp4 -i voice.wav -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=5[v]" -map "[v]" -map 1:a -c:a aac -shortest last-narrated.mp4`.

## Change durations

Top of `last_video.py`:

- `S1_DUR` ... `S6_DUR`: total seconds per scene. Each scene pads itself to exactly this
  length; a warning is logged if its animations overrun.
- `S1_BEATS` ... `S6_BEATS`: beat marks in seconds from the scene start (when the sliders
  sweep, when bars grow, per-step replay speed, when the closing card appears).

Typical retime: record the voice, measure each paragraph, set the matching `*_DUR`, adjust
the beat marks inside that scene if a sentence should land on a specific animation,
re-render only the changed scene and re-run the concat step. Update `cues.md` with the new
measured start/end times.

## Scenes

| Scene | Content | Data |
|---|---|---|
| `S1Micrograph` | expert-setting frame, then real lattice frames along focus, stig X, stig Y (-4..+4) | `cases.json` `lattice` |
| `S2Lattice` | 3D lattice (display grid of +/-5 steps around the start, not the recorded extent), one-axis moves, first paid scan | case-a reset event |
| `S3LearnedSearch` | case-a, Learned + Reserve: path, frames, scan counter, wrong STOP at 5, expert marker only after the stop | case-a `L+E` events |
| `S4StoppingRule` | rule card, then case-a under LAST: best-frame tracking, STOP masked until 24, stays (no return needed), success | case-a `L+E+F` events |
| `S5Results` | cap-25 bars with mean paid scans, 699 gains / 0 losses / +5.49 scans, footnote vs Classical | `figure-data.json` |
| `S6MatchedAndClose` | case-a side by side synchronised by paid scans; closing card | case-a events |
