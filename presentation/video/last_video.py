# ruff: noqa: F405  (manimlib is designed for star import)
"""LAST explainer video (silent, narration-ready), ManimGL 1.7.2.

Every plotted number is read from ../figures/figure-data.json and every episode
frame, setting and scan count from ../assets/cases.json. Nothing is typed by hand
except labels. See README.md for render commands and cues.md for narration cues.

Retiming: change the *_DUR constants (total seconds per scene) and the beat marks
inside each scene's BEATS dict (seconds from the scene start). A scene always
pads itself to exactly its *_DUR; if animations overrun, it logs a warning.
"""

from __future__ import annotations

import json
from pathlib import Path

from manimlib import *  # noqa: F401,F403

# --------------------------------------------------------------------------
# Timing (seconds). Narration windows from the script are noted per scene.
# --------------------------------------------------------------------------
S1_DUR = 19.0  # 0:00-0:19  micrograph and three controls
S2_DUR = 17.0  # 0:19-0:36  parameter lattice
S3_DUR = 19.0  # 0:36-0:55  learned search (case-a, Learned + Reserve)
S4_DUR = 24.0  # 0:55-1:19  stopping rule (case-a, LAST)
S5_DUR = 24.0  # 1:19-1:43  results at cap 25
S6_DUR = 17.0  # 1:43-2:00  matched example + closing card

S1_BEATS = dict(knobs=3.0, focus=4.5, stig_x=8.5, stig_y=12.0, settle=15.5)
S2_BEATS = dict(lattice=1.5, start=7.0, moves=8.5, reset=12.0)
S3_BEATS = dict(first_move=2.5, step=2.0, stop_hold=1.6, reveal_after=1.2)
S4_BEATS = dict(rules=0.5, replay=7.0, step=0.52, end_hold=1.3)
S5_BEATS = dict(classical=3.0, learned=7.5, last=11.5, cost=15.5, footnote=19.5)
S6_BEATS = dict(replay=1.5, per_scan=0.30, note=9.0, closing=12.0)

# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
PRES = HERE.parent
ASSETS = PRES / "assets"
CASES = json.loads((ASSETS / "cases.json").read_text(encoding="utf-8"))
FIGDATA = json.loads(
    (PRES / "figures" / "figure-data.json").read_text(encoding="utf-8")
)
CASE = {c["id"]: c for c in CASES["cases"]}
CAP = CASE["case-a"]["cap"]

# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
BG = "#0f1115"
FG = "#ececec"
MUTED = "#9a9fa8"
DIM = "#5b606a"
C_LAST = "#d4561c"
C_LE = "#3a7dbf"
C_CLASSICAL = "#8c8f96"
TRIAD_ORIGIN = np.array([-1.15, -3.45, 0])
FONT = "Segoe UI"
MINUS = "\u2212"


def T(s, size=30, color=FG, weight=NORMAL, **kw):
    # ManimGL 1.7.2 Text ignores the color kwarg, so set the fill explicitly.
    m = Text(s, font=FONT, font_size=size, weight=weight, **kw)
    m.set_fill(color, 1.0)
    return m


def signed(v):
    v = int(v)
    return f"+{v}" if v > 0 else (f"{MINUS}{-v}" if v < 0 else "0")


def frame_path(rel):
    return str(ASSETS / rel)


def image(rel, height):
    return ImageMobject(frame_path(rel), height=height)


class Base(Scene):
    DUR = 10.0

    def setup(self):
        self.camera.background_rgba = [*hex_to_rgb(BG), 1.0]

    def until(self, t):
        dt = t - self.time
        if dt > 1e-3:
            self.wait(dt)

    def pad(self):
        if self.time > self.DUR + 1e-3:
            log.warning(
                f"{type(self).__name__} overran: {self.time:.2f}s > {self.DUR}s"
            )
        self.until(self.DUR)


# --------------------------------------------------------------------------
# Lattice drawn by explicit oblique projection (episode-relative coordinates:
# the start is the origin; the expert setting is never marked until an
# episode has ended).
# --------------------------------------------------------------------------
class LatticeView:
    def __init__(
        self, center=LEFT * 3.4 + DOWN * 0.4, scale=0.33, ang=0.6, depth=0.62, half=5
    ):
        self.center = np.array(center, dtype=float)
        self.scale = scale
        self.ang = ang  # screen direction of the stig X (depth) axis
        self.depth = depth  # foreshortening of the depth axis
        self.half = half
        r = range(-half, half + 1)
        self.grid = np.array([(f, x, y) for f in r for x in r for y in r], dtype=float)

    def proj(self, p, ang=None):
        """Oblique projection: focus -> right, stig Y -> up, stig X -> receding diagonal."""
        ang = self.ang if ang is None else ang
        p = np.atleast_2d(np.asarray(p, dtype=float))
        f, sx, sy = p[:, 0], p[:, 1], p[:, 2]
        out = np.zeros((len(p), 3))
        out[:, 0] = (f + self.depth * sx * np.cos(ang)) * self.scale
        out[:, 1] = (sy + self.depth * sx * np.sin(ang)) * self.scale
        return out + self.center

    def pt(self, p):
        return self.proj(p)[0]

    def cloud(self):
        d = DotCloud(self.proj(self.grid), color=GREY_B, opacity=0.5, radius=0.02)
        return d

    def box(self):
        h = self.half
        corners = [
            np.array(c)
            for c in [(a, b, c) for a in (-h, h) for b in (-h, h) for c in (-h, h)]
        ]
        lines = VGroup()
        for i, a in enumerate(corners):
            for b in corners[i + 1 :]:
                if np.sum(a != b) == 1:
                    lines.add(
                        Line(
                            self.pt(a),
                            self.pt(b),
                            stroke_width=1.2,
                            stroke_color=DIM,
                            stroke_opacity=0.8,
                        )
                    )
        return lines

    def triad(self, origin, length=0.9):
        g = VGroup()
        names = ["focus", "stig X", "stig Y"]
        for i, name in enumerate(names):
            e = np.zeros(3)
            e[i] = 1
            d = self.proj(e)[0] - self.proj(np.zeros(3))[0]
            d = d / np.linalg.norm(d) * length
            arr = Arrow(origin, origin + d, buff=0, thickness=2.0, fill_color=MUTED)
            lab = T(name, 22, MUTED).move_to(origin + d * 1.38)
            g.add(arr, lab)
        return g


def counter_text(charged, cap=CAP, color=FG):
    g = VGroup(
        T("paid scans", 24, MUTED),
        T(f"{charged}", 40, color, weight=BOLD),
        T(f"/ {cap}", 28, MUTED),
    )
    g.arrange(RIGHT, buff=0.18, aligned_edge=DOWN)
    return g


def setting_text(acq):
    return T(
        f"focus {signed(acq[0])}   stig X {signed(acq[1])}   stig Y {signed(acq[2])}   (steps from start)",
        19,
        MUTED,
    )


def sharp_text(ev):
    return T(f"sharpness (log steer_lmin) {ev['steer_lmin_log']:.2f}", 19, MUTED)


def acquisitions(arm):
    """Events that produced a paid frame, in order (reset and acquire)."""
    return [e for e in arm["events"] if e["kind"] in ("reset", "acquire")]


def state_at(arm, k):
    """Last paid-frame event with charged <= k (synchronisation by paid scans)."""
    best = None
    for e in acquisitions(arm):
        if e["charged"] <= k:
            best = e
    return best


# --------------------------------------------------------------------------
# Episode panel: lattice + current frame + counter, driven by real events.
# --------------------------------------------------------------------------
class EpisodePanel:
    def __init__(
        self, scene, lv, color, img_center=RIGHT * 3.75 + DOWN * 0.25, img_h=4.3
    ):
        self.scene, self.lv, self.color = scene, lv, color
        self.img_center, self.img_h = np.array(img_center), img_h
        self.img = None
        self.counter = None
        self.info = None
        self.tag = None
        self.cur = Dot(lv.pt((0, 0, 0)), radius=0.085, fill_color=color)
        self.trail = VGroup()
        self.visited = VGroup()

    def frame_border(self):
        return Rectangle(
            width=self.img_h + 0.06,
            height=self.img_h + 0.06,
            stroke_color=DIM,
            stroke_width=1.5,
        ).move_to(self.img_center)

    def show_event(self, ev, cap=CAP, counter_color=FG):
        s = self.scene
        new = image(ev["frame_file"], self.img_h).move_to(self.img_center)
        if self.img is not None:
            s.remove(self.img)
        s.add(new)
        self.img = new
        c = counter_text(ev["charged"], cap, counter_color)
        c.next_to(new, UP, buff=0.22).align_to(new, LEFT)
        if self.counter is not None:
            s.remove(self.counter)
        s.add(c)
        self.counter = c
        info = VGroup(setting_text(ev["acquired"]), sharp_text(ev)).arrange(
            DOWN, buff=0.1, aligned_edge=LEFT
        )
        info.next_to(new, DOWN, buff=0.16).align_to(new, LEFT)
        if self.info is not None:
            s.remove(self.info)
        s.add(info)
        self.info = info
        if self.tag is not None:
            s.remove(self.tag)
            self.tag = None
        if ev.get("recorded") is False:
            tag = T("simulator-rendered margin frame", 18, MUTED)
            bg = BackgroundRectangle(tag, fill_color=BG, fill_opacity=0.8, buff=0.06)
            self.tag = VGroup(bg, tag).move_to(
                new.get_corner(DR) + UL * 0.28, aligned_edge=DR
            )
            s.add(self.tag)

    def move_to(self, acq, run_time):
        p = self.lv.pt(acq)
        a = self.cur.get_center()
        anims = [self.cur.animate.move_to(p)]
        if np.linalg.norm(p - a) > 1e-6:
            seg = Line(
                a, p, stroke_color=self.color, stroke_width=3, stroke_opacity=0.85
            )
            self.trail.add(seg)
            anims.append(ShowCreation(seg))
        self.scene.play(*anims, run_time=run_time, rate_func=smooth)
        vis = Dot(p, radius=0.045, fill_color=self.color, fill_opacity=0.6)
        self.visited.add(vis)
        self.scene.add(vis)
        self.scene.bring_to_front(self.cur)


def target_marker(lv, rel, color=FG):
    p = lv.pt(rel)
    sq = Square(0.32, stroke_color=color, stroke_width=3).rotate(PI / 4).move_to(p)
    return sq


# ==========================================================================
# Scene 1 - micrograph and three controls
# ==========================================================================
class S1Micrograph(Base):
    DUR = S1_DUR

    def construct(self):
        B = S1_BEATS
        lat = CASES["lattice"]
        img_c = LEFT * 3.1 + UP * 0.1
        H = 5.6

        def img(rel):
            return image(rel, H).move_to(img_c)

        cur = img(lat["focus"][4])
        border = Rectangle(
            width=H + 0.06, height=H + 0.06, stroke_color=DIM, stroke_width=1.5
        ).move_to(img_c)
        cap = T("Recorded SEM micrograph at the expert setting", 22, MUTED).next_to(
            border, DOWN, buff=0.2
        )
        credit = T("SEM-FASTGym v1.0 (CC BY 4.0)", 18, DIM).to_corner(DR, buff=0.3)
        self.play(FadeIn(cur), FadeIn(border), run_time=1.2)
        self.play(FadeIn(cap), FadeIn(credit), run_time=0.8)

        # three knobs as sliders over -4..+4 lattice steps
        names = [
            ("focus", "Focus"),
            ("stig_x", "Stigmator X"),
            ("stig_y", "Stigmator Y"),
        ]
        x0, x1 = 1.6, 5.9
        ys = [1.7, 0.0, -1.7]
        sliders = {}
        all_sl = VGroup()
        for (key, name), y in zip(names, ys):
            lab = T(name, 30, FG).move_to([x0, y + 0.55, 0], aligned_edge=LEFT)
            line = Line([x0, y, 0], [x1, y, 0], stroke_color=DIM, stroke_width=3)
            ticks = VGroup(
                *[
                    Line(
                        [x0 + (x1 - x0) * i / 8, y - 0.1, 0],
                        [x0 + (x1 - x0) * i / 8, y + 0.1, 0],
                        stroke_color=DIM,
                        stroke_width=2,
                    )
                    for i in range(9)
                ]
            )
            knob = Dot([x0 + (x1 - x0) * 0.5, y, 0], radius=0.11, fill_color=FG)
            val = T("0", 26, MUTED).move_to([x1 + 0.45, y, 0])
            sliders[key] = dict(knob=knob, val=val, y=y)
            all_sl.add(VGroup(lab, line, ticks, knob, val))
        unit = T("steps from the expert setting", 20, DIM).move_to(
            [(x0 + x1) / 2, -2.55, 0]
        )
        self.until(B["knobs"])
        self.play(
            LaggedStartMap(FadeIn, all_sl, lag_ratio=0.2), FadeIn(unit), run_time=1.2
        )
        for sl in sliders.values():
            self.bring_to_front(sl["knob"])
        self.remove(cap)
        cap = T(
            "Recorded SEM micrograph (SEM-FASTGym lattice frame)", 22, MUTED
        ).next_to(border, DOWN, buff=0.2)
        self.add(cap)

        def sweep(key, seq, dt):
            nonlocal cur
            sl = sliders[key]
            for i in seq:
                new = img(lat[key][i + 4])
                self.remove(cur)
                self.add(new)
                self.bring_to_front(border)
                cur = new
                newval = T(signed(i), 26, FG if i else MUTED).move_to(sl["val"])
                self.remove(sl["val"])
                self.add(newval)
                sl["val"] = newval
                self.play(
                    sl["knob"].animate.move_to(
                        [x0 + (x1 - x0) * (i + 4) / 8, sl["y"], 0]
                    ),
                    run_time=dt,
                    rate_func=linear,
                )

        path = [1, 2, 3, 4, 3, 2, 1, 0, -1, -2, -3, -4, -3, -2, -1, 0]
        for key in ("focus", "stig_x", "stig_y"):
            self.until(B[key])
            sliders[key]["knob"].set_fill(C_LAST)
            sweep(key, path, 0.2)
            sliders[key]["knob"].set_fill(FG)
        self.until(B["settle"])
        q = T("Three coupled controls: which combination is sharp?", 28, FG).to_edge(
            UP, buff=0.45
        )
        self.play(FadeIn(q), run_time=0.8)
        self.pad()


# ==========================================================================
# Scene 2 - parameter lattice, one-axis moves, scans cost
# ==========================================================================
class S2Lattice(Base):
    DUR = S2_DUR

    def construct(self):
        B = S2_BEATS
        lv = LatticeView()
        title = T("SEM-FASTGym: recorded images on a 3D settings lattice", 30).to_edge(
            UP, buff=0.4
        )
        self.play(FadeIn(title), run_time=1.0)
        self.until(B["lattice"])
        yaw = ValueTracker(lv.ang - 0.9)
        cloud = lv.cloud()
        box = lv.box()

        def upd_cloud(m):
            m.set_points(lv.proj(lv.grid, ang=yaw.get_value()))

        def upd_box(m):
            h = lv.half
            corners = [
                np.array(c)
                for c in [(a, b, c) for a in (-h, h) for b in (-h, h) for c in (-h, h)]
            ]
            k = 0
            for i, a in enumerate(corners):
                for b in corners[i + 1 :]:
                    if np.sum(a != b) == 1:
                        m[k].put_start_and_end_on(
                            lv.proj(a, ang=yaw.get_value())[0],
                            lv.proj(b, ang=yaw.get_value())[0],
                        )
                        k += 1

        cloud.add_updater(upd_cloud)
        box.add_updater(upd_box)
        upd_cloud(cloud)
        upd_box(box)
        triad_origin = TRIAD_ORIGIN
        self.play(FadeIn(cloud), FadeIn(box), run_time=1.2)
        self.play(yaw.animate.set_value(lv.ang), run_time=3.5, rate_func=smooth)
        cloud.clear_updaters()
        box.clear_updaters()
        triad = lv.triad(triad_origin, 0.75)
        self.play(FadeIn(triad), run_time=0.8)

        self.until(B["start"])
        o = lv.pt((0, 0, 0))
        start = Dot(o, radius=0.09, fill_color=FG)
        ring = Circle(radius=0.2, stroke_color=FG, stroke_width=2).move_to(o)
        slab = T("start", 22, FG).next_to(ring, UP + LEFT, buff=0.02)
        self.play(FadeIn(start), ShowCreation(ring), FadeIn(slab), run_time=0.8)

        self.until(B["moves"])
        arrows = VGroup()
        for ax in range(3):
            for s in (-2, -1, 1, 2):
                e = np.zeros(3)
                e[ax] = s
                arrows.add(
                    Arrow(o, lv.pt(e), buff=0.1, thickness=1.6, fill_color=MUTED)
                )
        acts = (
            VGroup(
                T("each step, the controller can:", 24, MUTED),
                T("move one axis by 1 or 2 steps", 26, FG),
                T("acquire an image  (1 paid scan)", 26, FG),
                T("or stop", 26, FG),
            )
            .arrange(DOWN, buff=0.18, aligned_edge=LEFT)
            .move_to([3.7, 1.0, 0])
        )
        self.play(
            LaggedStartMap(GrowArrow, arrows, lag_ratio=0.06),
            FadeIn(acts[:2]),
            run_time=1.5,
        )
        self.play(FadeIn(acts[2:]), run_time=0.8)

        # The real first paid scan of the case-a episode: the reset frame.
        self.until(B["reset"])
        ev = acquisitions(CASE["case-a"]["arms"]["L+E"])[0]
        self.play(FadeOut(acts), FadeOut(arrows), run_time=0.6)
        panel = EpisodePanel(self, lv, FG)
        self.play(FadeIn(panel.frame_border()), run_time=0.4)
        panel.show_event(ev)
        cost = T("every acquisition costs one scan", 26, FG).move_to([3.75, -3.55, 0])
        self.play(FadeIn(cost), Flash(panel.counter[1], color=FG), run_time=1.0)
        self.pad()


def lattice_base(scene, lv):
    cloud = lv.cloud()
    box = lv.box()
    triad = lv.triad(TRIAD_ORIGIN, 0.75)
    o = lv.pt((0, 0, 0))
    ring = Circle(radius=0.2, stroke_color=FG, stroke_width=2).move_to(o)
    slab = T("start", 22, FG).next_to(ring, UP + LEFT, buff=0.02)
    scene.add(cloud, box, triad, ring, slab)
    return VGroup(box, triad, ring, slab), cloud


# ==========================================================================
# Scene 3 - learned search, case-a, Learned + Reserve stops early
# ==========================================================================
class S3LearnedSearch(Base):
    DUR = S3_DUR

    def construct(self):
        B = S3_BEATS
        case = CASE["case-a"]
        arm = case["arms"]["L+E"]
        lv = LatticeView()
        base, cloud = lattice_base(self, lv)
        title = T("Learned search (Learned + Reserve, early stopping)", 30).to_edge(
            UP, buff=0.4
        )
        sub = T(
            "small model: sharpness measurements + its previous observations", 20, MUTED
        ).next_to(title, DOWN, buff=0.12)
        self.add(title, sub)
        panel = EpisodePanel(self, lv, C_LE)
        self.add(panel.frame_border())
        acq = acquisitions(arm)
        panel.show_event(acq[0])
        self.add(panel.cur)
        self.until(B["first_move"])
        for ev in acq[1:]:
            t0 = self.time
            panel.move_to(ev["acquired"], run_time=0.55)
            panel.show_event(ev)
            self.until(t0 + B["step"])
        stop = [e for e in arm["events"] if e["kind"] == "stop"][0]
        assert stop["charged"] == acq[-1]["charged"]
        badge = T(f"STOP at scan {stop['charged']}", 30, C_LE, weight=BOLD).move_to(
            [3.75, -3.55, 0]
        )
        self.remove(panel.info)
        self.play(FadeIn(badge, scale=1.2), run_time=0.5)
        self.wait(B["stop_hold"])
        # Episode is over: only now mark the expert setting.
        tgt = case["target_relative"]
        mk = target_marker(lv, tgt)
        mlab = T("expert setting", 20, FG).next_to(mk, RIGHT, buff=0.1)
        dist = arm["distance"]
        dl = DashedLine(
            lv.pt(arm["last_acquired"]), lv.pt(tgt), stroke_color=FG, stroke_width=2
        )
        verdict = T(
            f"wrong stop: {dist} steps from the expert setting", 24, FG
        ).move_to([-3.3, 2.55, 0])
        self.play(ShowCreation(mk), FadeIn(mlab), ShowCreation(dl), run_time=1.0)
        self.play(FadeIn(verdict), run_time=0.6)
        self.pad()


# ==========================================================================
# Scene 4 - the stopping rule, case-a under LAST
# ==========================================================================
class S4StoppingRule(Base):
    DUR = S4_DUR

    def construct(self):
        B = S4_BEATS
        case = CASE["case-a"]
        arm = case["arms"]["L+E+F"]
        cap = case["cap"]
        lv = LatticeView()
        title = T("LAST: same model, new stopping rule", 30).to_edge(UP, buff=0.4)
        self.add(title)
        rules = (
            VGroup(
                T(f"1.  STOP is masked until scan {cap - 1}  (cap {MINUS} 1)", 26, FG),
                T(
                    "2.  remember the best acquired frame (highest log steer_lmin)",
                    26,
                    FG,
                ),
                T(
                    f"3.  at scan {cap - 1}: if already there, stay (no extra scan);",
                    26,
                    FG,
                ),
                T("otherwise return to it (one paid scan), then stop", 26, FG),
            )
            .arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            .move_to(ORIGIN + DOWN * 0.2)
        )
        rules[3].shift(RIGHT * 0.42)
        note = (
            T("Rule, applied the same way to every start.", 20, MUTED)
            .next_to(rules, DOWN, buff=0.4)
            .align_to(rules, LEFT)
        )
        self.until(B["rules"])
        self.play(LaggedStartMap(FadeIn, rules, lag_ratio=0.4), run_time=3.0)
        self.play(FadeIn(note), run_time=0.6)
        self.until(B["replay"] - 0.8)
        self.play(FadeOut(rules), FadeOut(note), run_time=0.8)

        # Replay case-a under LAST, with the real events.
        base, cloud = lattice_base(self, lv)
        sub = T("same start as before (case-a)", 20, MUTED).next_to(
            title, DOWN, buff=0.12
        )
        self.add(sub)
        panel = EpisodePanel(self, lv, C_LAST)
        self.add(panel.frame_border())
        acq = acquisitions(arm)
        panel.show_event(acq[0])
        self.add(panel.cur)
        best = Circle(radius=0.17, stroke_color=FG, stroke_width=2.5).move_to(
            lv.pt(acq[0]["acquired"])
        )
        best_val = acq[0]["steer_lmin_log"]

        def best_legend(v):
            g = VGroup(
                Circle(radius=0.12, stroke_color=FG, stroke_width=2.5),
                T(f"best frame so far: log steer_lmin {v:.2f}", 20, FG),
            ).arrange(RIGHT, buff=0.15)
            return g.move_to([-3.4, 2.12, 0])

        best_lab = best_legend(best_val)
        mask = T(f"STOP masked until scan {cap - 1}", 22, MUTED).move_to([-3.4, 2.6, 0])
        self.add(best, best_lab, mask)
        for ev in acq[1:]:
            t0 = self.time
            panel.move_to(ev["acquired"], run_time=B["step"] * 0.55)
            panel.show_event(ev)
            anims = []
            if ev["steer_lmin_log"] > best_val + 1e-12:
                best_val = ev["steer_lmin_log"]
                p = lv.pt(ev["acquired"])
                new_lab = best_legend(best_val)
                anims += [best.animate.move_to(p), FadeOut(best_lab), FadeIn(new_lab)]
                best_lab = new_lab
            if ev["charged"] >= cap - 1:
                newmask = T(f"scan {cap - 1}: STOP allowed", 22, C_LAST).move_to(mask)
                anims += [FadeOut(mask), FadeIn(newmask)]
                mask = newmask
            if anims:
                self.play(*anims, run_time=B["step"] * 0.4)
            self.until(t0 + B["step"])

        # What actually happens at cap-1 in case-a: read from the events.
        evs = arm["events"]
        returned = any(e["kind"] == "return_requested" for e in evs)
        stop = [e for e in evs if e["kind"] == "stop"][0]
        if returned:
            msg = "best frame elsewhere: return (1 paid scan), then STOP"
        else:
            msg = "already at the best frame: stay (no extra scan), STOP"
        self.remove(panel.info)
        m1 = T(msg, 22, FG).move_to([3.75, -3.0, 0])
        badge = T(f"STOP at scan {stop['charged']}", 30, C_LAST, weight=BOLD).move_to(
            [3.75, -3.6, 0]
        )
        self.play(FadeIn(m1), FadeIn(badge, scale=1.2), run_time=0.6)
        self.wait(B["end_hold"])
        # Episode over: reveal the expert setting.
        tgt = case["target_relative"]
        mk = target_marker(lv, tgt)
        first = next(
            e["charged"] for e in acquisitions(arm) if list(e["acquired"]) == list(tgt)
        )
        verdict = T(
            f"success: expert setting (first reached at scan {first})", 24, FG
        ).move_to(mask)
        self.play(ShowCreation(mk), FadeOut(mask), FadeIn(verdict), run_time=0.8)
        self.pad()


# ==========================================================================
# Scene 5 - results at cap 25
# ==========================================================================
class S5Results(Base):
    DUR = S5_DUR

    def construct(self):
        B = S5_BEATS
        rows = {r["arm"]: r for r in FIGDATA["primary_arms"] if r["cap"] == CAP}
        pair = FIGDATA["paired"][f"{CAP}:L+E+F:L+E"]
        vs_cl = FIGDATA["paired"][f"{CAP}:L+E+F:history"]
        arms = [
            ("history", "Classical", C_CLASSICAL),
            ("L+E", "Learned + Reserve", C_LE),
            ("L+E+F", "LAST", C_LAST),
        ]
        n_vol = len({v["volume"] for v in FIGDATA["paired_volumes"] if v["cap"] == CAP})
        starts = rows["L+E+F"]["starts"]

        title = T(f"Exact-stop success at a {CAP}-scan cap", 34).to_edge(UP, buff=0.45)
        sub = T(
            f"offline replay, {n_vol} validation volumes, {starts:,} starts per arm",
            22,
            MUTED,
        ).next_to(title, DOWN, buff=0.12)
        self.play(FadeIn(title), FadeIn(sub), run_time=1.0)

        x_bar, scale = -2.2, 6.0 / 60.0
        ys = [1.25, 0.05, -1.15]
        hdr = T("mean paid scans", 20, MUTED).move_to([6.0, 2.05, 0])
        axis = Line(
            [x_bar, 1.85, 0], [x_bar, -1.75, 0], stroke_color=DIM, stroke_width=2
        )
        self.play(FadeIn(axis), FadeIn(hdr), run_time=0.6)
        beats = [B["classical"], B["learned"], B["last"]]
        for (key, label, col), y, t in zip(arms, ys, beats):
            r = rows[key]
            self.until(t)
            lab = T(label, 30, col if key != "history" else FG).move_to(
                [x_bar - 0.3, y, 0], aligned_edge=RIGHT
            )
            w = r["exact_volume_percent"] * scale
            bar = Rectangle(
                width=w, height=0.72, fill_color=col, fill_opacity=1, stroke_width=0
            )
            bar.move_to([x_bar, y, 0], aligned_edge=LEFT)
            val = T(f"{r['exact_volume_percent']:.1f}%", 32, FG, weight=BOLD).next_to(
                bar, RIGHT, buff=0.2
            )
            sc = T(f"{r['mean_scans']:.1f}", 28, MUTED).move_to([6.0, y, 0])
            self.play(FadeIn(lab), GrowFromEdge(bar, LEFT), run_time=1.0)
            self.play(FadeIn(val), FadeIn(sc), run_time=0.5)

        self.until(B["cost"])
        l1 = T("LAST vs Learned + Reserve on identical starts:", 24, MUTED)
        l2 = T(
            f"{pair['gains']} gains   {pair['losses']} losses   +{pair['extra_scans']:.2f} paid scans per run",
            30,
            FG,
        )
        g = VGroup(l1, l2).arrange(DOWN, buff=0.12).move_to([0.4, -2.35, 0])
        l2.set_parts_color(f"+{pair['extra_scans']:.2f} paid scans per run", C_LAST)
        self.play(FadeIn(g), run_time=0.8)
        self.until(B["footnote"])
        pooled = rows["L+E+F"]["exact_pooled_percent"]
        fn = T(
            f"Volume-weighted rates (pooled LAST {pooled:.1f}%). LAST vs Classical: "
            f"{vs_cl['gains']:,} gains, {vs_cl['losses']} losses, so not better on every start.",
            18,
            MUTED,
        )
        fn.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(fn), run_time=0.8)
        self.pad()


# ==========================================================================
# Scene 6 - matched example side by side, then closing card
# ==========================================================================
class S6MatchedAndClose(Base):
    DUR = S6_DUR

    def construct(self):
        B = S6_BEATS
        case = CASE["case-a"]
        cap = case["cap"]
        title = T("Same start, two stopping rules", 32).to_edge(UP, buff=0.4)
        sub = T("synchronized by paid scans", 20, MUTED).next_to(title, DOWN, buff=0.12)
        self.play(FadeIn(title), FadeIn(sub), run_time=0.8)
        H = 4.0
        sides = [
            ("L+E", "Learned + Reserve (early stop)", C_LE, LEFT * 3.4),
            ("L+E+F", "LAST (full budget)", C_LAST, RIGHT * 3.4),
        ]
        st = {}
        for key, name, col, cx in sides:
            arm = case["arms"][key]
            c = cx + DOWN * 0.35
            border = Rectangle(
                width=H + 0.06, height=H + 0.06, stroke_color=col, stroke_width=2.5
            ).move_to(c)
            lab = T(name, 26, col).next_to(border, UP, buff=0.65)
            self.add(border, lab)
            st[key] = dict(
                arm=arm,
                c=c,
                img=None,
                cnt=None,
                last=None,
                border=border,
                col=col,
                end=max(e["charged"] for e in arm["events"]),
            )

        def show(key, k):
            d = st[key]
            ev = state_at(d["arm"], k)
            if d["last"] is not ev:
                im = image(ev["frame_file"], H).move_to(d["c"])
                if d["img"] is not None:
                    self.remove(d["img"])
                self.add(im)
                d["img"] = im
                d["last"] = ev
            cnt = counter_text(ev["charged"], cap).next_to(d["border"], UP, buff=0.1)
            if d["cnt"] is not None:
                self.remove(d["cnt"])
            self.add(cnt)
            d["cnt"] = cnt

        for key in st:
            show(key, 1)
        self.until(B["replay"])
        kmax = max(d["end"] for d in st.values())
        done = set()
        for k in range(1, kmax + 1):
            for key, d in st.items():
                if k <= d["end"]:
                    show(key, k)
                if k == d["end"] and key not in done:
                    done.add(key)
                    ok = d["arm"]["success"]
                    txt = (
                        f"STOP at scan {d['end']}: expert setting"
                        if ok
                        else f"STOP at scan {d['end']}: {d['arm']['distance']} steps from expert"
                    )
                    b = T(
                        txt, 24, FG if ok else MUTED, weight=BOLD if ok else NORMAL
                    ).next_to(d["border"], DOWN, buff=0.2)
                    self.add(b)
            self.wait(B["per_scan"])

        self.until(B["note"])
        note = T(
            "Offline replay on SEM-FASTGym data, not a live microscope", 22, MUTED
        ).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(note), run_time=0.6)
        self.until(B["closing"] - 0.8)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
        c1 = T("LAST", 72, C_LAST, weight=BOLD)
        c2 = T("Learned Autofocus and Stigmation Tuning", 36, FG)
        c3 = T("Microscopy Hackathon 3, challenge 3.25", 28, MUTED)
        c4 = T(
            "Offline replay on SEM-FASTGym recorded data, not a live microscope",
            24,
            MUTED,
        )
        c5 = T("Data: SEM-FASTGym v1.0 (CC BY 4.0)", 22, MUTED)
        c6 = T("[code and demo links]", 22, DIM)
        card = VGroup(c1, c2, c3, c4, c5, c6).arrange(DOWN, buff=0.28)
        c4.shift(DOWN * 0.25)
        c5.shift(DOWN * 0.25)
        c6.shift(DOWN * 0.25)
        self.play(FadeIn(card, lag_ratio=0.15), run_time=1.5)
        self.pad()


SCENES = [
    "S1Micrograph",
    "S2Lattice",
    "S3LearnedSearch",
    "S4StoppingRule",
    "S5Results",
    "S6MatchedAndClose",
]
