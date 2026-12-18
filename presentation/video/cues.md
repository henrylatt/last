# Voiceover cue sheet: LAST explainer (silent cut)

Cut: `last-silent-1080p.mp4` (rendered outside the repository), 1920x1080, 30 fps, no audio,
3,604 frames = **2:00.13**. Times below are measured from the rendered clips (frame counts / 30).
Narration is the approved script, copied verbatim. Event times inside a scene are computed from the
beat constants in `last_video.py` (about ±0.1 s).

| # | Scene | Start | End | Length |
|---|---|---|---|---|
| 1 | S1Micrograph | 0:00.00 | 0:19.03 | 19.03 s |
| 2 | S2Lattice | 0:19.03 | 0:36.07 | 17.03 s |
| 3 | S3LearnedSearch | 0:36.07 | 0:55.10 | 19.03 s |
| 4 | S4StoppingRule | 0:55.10 | 1:19.10 | 24.00 s |
| 5 | S5Results | 1:19.10 | 1:43.10 | 24.00 s |
| 6 | S6MatchedAndClose | 1:43.10 | 2:00.13 | 17.03 s |

---

## 1. 0:00.00 – 0:19.03: micrograph and three controls

> Imagine trying to focus an electron microscope with three knobs. Move the focus too far, and details disappear. Adjust the two stigmators incorrectly, and the image becomes distorted along different directions. Finding the right combination can take several attempts.

- 0:00: recorded frame at the expert setting fades in (credit: SEM-FASTGym v1.0, CC BY 4.0).
- 0:03: three sliders appear (Focus, Stigmator X, Stigmator Y; -4..+4 steps).
- 0:04.5 – 0:07.7: focus sweeps +4 then -4 using real lattice frames. *"Move the focus too far..."*
- 0:08.5 – 0:11.7: stigmator X sweep; 0:12.0 – 0:15.2: stigmator Y sweep. *"Adjust the two stigmators..."*
- 0:15.5: "Three coupled controls: which combination is sharp?" *"Finding the right combination..."*

## 2. 0:19.03 – 0:36.07: parameter lattice

> SEM-FASTGym records real images at combinations of these settings. We can visualize them as a three-dimensional lattice. At each step, the controller can adjust one coordinate, acquire an image, or decide to stop. Every acquisition costs a scan.

- 0:19.0: title. 0:20.5 – 0:25.2: lattice fades in and turns into view; axis triad at 0:25.2.
- 0:26.0: start point marked. 0:27.5 – 0:29.8: one-axis moves (±1, ±2) and the action list. *"At each step..."*
- ~0:32.1: first real frame of the case-a episode, **paid scans 1 / 25**, "every acquisition costs one scan". *"Every acquisition costs a scan."*

## 3. 0:36.07 – 0:55.10: learned search

> We trained a small model to choose adjustments using sharpness measurements and its previous observations. During testing, we noticed an interesting problem: the controller often stopped before finding the expert setting.

- Case-a, Learned + Reserve (blue). Counter from `charged`: **2** at ~0:39.1 (simulator-rendered margin frame, labelled), **3** ~0:41.1, **4** ~0:43.1, **5** ~0:45.1.
- ~0:46.6: **STOP at scan 5**. *"...the controller often stopped..."* lands best here.
- ~0:48.7: expert setting revealed only after the stop; ~0:49.7: "wrong stop: 3 steps from the expert setting".

## 4. 0:55.10 – 1:19.10: stopping and reserve

> So instead of changing the model, we changed the stopping rule. LAST continues searching, remembering the best image it has acquired. At the end of its scan budget, it uses the remaining acquisition to return there, if needed.

- 0:55.6 – 0:58.6: rule card: STOP masked until scan 24 (cap − 1); remember the best acquired frame (log steer_lmin); at scan 24 stay (no extra scan) or return (one paid scan).
- 1:02.1 – 1:14.1: same start under LAST (orange), counter 1 → 24 from `charged`; the "best frame so far" ring moves when log steer_lmin improves (last update at scan 17, value 5.22). *"...remembering the best image it has acquired."*
- ~1:13.8: scan 24, "STOP allowed". ~1:14.1: "already at the best frame: stay (no extra scan), STOP" + **STOP at scan 24**. *"...to return there, if needed."* In case-a no return was needed; the return is stated as the rule only.
- ~1:16.0: expert setting revealed: "success: expert setting (first reached at scan 17)".

## 5. 1:19.10 – 1:43.10: results

> At a limit of twenty-five scans, our cached classical search succeeded seventeen percent of the time. The learned search with a return rule reached forty-one percent. LAST reached fifty-six percent on the eight validation volumes. It costs about five and a half extra scans per run.

- 1:19.1: "Exact-stop success at a 25-scan cap · offline replay, 8 validation volumes, 4,288 starts per arm".
- 1:22.1: **Classical 17.4%** (mean 18.1 paid scans). *"...seventeen percent..."*
- 1:26.6: **Learned + Reserve 41.2%** (18.8). *"...forty-one percent."*
- 1:30.6: **LAST 55.6%** (24.3). *"...fifty-six percent..."* (55.61 volume-weighted; pooled 56.4% in the footnote.)
- 1:34.6: **699 gains, 0 losses, +5.49 paid scans per run** (LAST vs Learned + Reserve, identical starts). *"It costs about five and a half extra scans per run."*
- 1:38.6: footnote: volume-weighted rates; LAST vs Classical 1,932 gains, 287 losses, not better on every start.

## 6. 1:43.10 – 2:00.13: matched example and closing

> Here is the same starting setting under both stopping rules. Continuing the search can recover an optimum that early stopping misses. This is an offline replay, not a live microscope result. Our code and recorded comparisons are available in the LAST repository.

- 1:43.1: "Same start, two stopping rules · synchronized by paid scans".
- 1:44.6 – 1:51.5: side-by-side replay, one paid scan per 0.3 s. Left stops at ~1:45.8 (**STOP at scan 5: 3 steps from expert**) and holds; right reaches **STOP at scan 24: expert setting** at ~1:51.5.
- 1:52.1: "Offline replay on SEM-FASTGym data, not a live microscope". *"This is an offline replay..."*
- 1:55.1 – 2:00.13: closing card: LAST: Learned Autofocus and Stigmation Tuning; Microscopy Hackathon 3, challenge 3.25; offline-replay note; Data: SEM-FASTGym v1.0 (CC BY 4.0); placeholder "[code and demo links]". *"Our code and recorded comparisons..."*

## Retiming notes

If a read runs long, lengthen that scene's `*_DUR` (the scene simply holds its final state
longer) and re-render only that scene; then update the table above from
`ffmpeg -i <scene>.mp4 -map 0:v -c copy -f null -` frame counts.
