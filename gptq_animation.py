"""
GPTQ: Generalized Post-Training Quantization
Manim Animation Script

Requirements:
    pip install manim

Run with:
    manim -pql gptq_animation.py GPTQAnimation        # Low quality preview
    manim -pqh gptq_animation.py GPTQAnimation        # High quality render
"""

from manim import *
import numpy as np

# ─────────────────────────────────────────────
#  Color palette
# ─────────────────────────────────────────────
BG        = "#0D1117"
ACCENT1   = "#58A6FF"   # blue
ACCENT2   = "#3FB950"   # green
ACCENT3   = "#F78166"   # red/orange
ACCENT4   = "#D2A8FF"   # purple
NEUTRAL   = "#8B949E"
WHITE_ish = "#E6EDF3"
YELLOW_C  = "#E3B341"


class GPTQAnimation(Scene):
    """
    Single scene — each 'slide' is a method called in sequence.

    Run:
        manim -pql gptq_animation.py GPTQAnimation
        manim -pqh gptq_animation.py GPTQAnimation
    """

    def construct(self):
        self.camera.background_color = BG
        self.s01_title()
        self.s02_quant_problem()
        self.s03_rounding()
        self.s04_objective()
        self.s05_hessian()
        self.s06_algorithm()
        self.s07_visualisation()
        self.s08_cholesky()
        self.s09_results()
        self.s10_comparison()
        self.s11_summary()

    # ── helpers ───────────────────────────────────────────────────────────
    def _heading(self, text, color=ACCENT1):
        h = Text(text, font_size=38, color=color, weight=BOLD)
        h.to_edge(UP, buff=0.4)
        self.play(Write(h))
        return h

    def _outro(self):
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])
        self.clear()

    @staticmethod
    def _bit_row(n, color):
        return VGroup(*[
            Square(side_length=0.20, color=color, fill_opacity=0.4)
            for _ in range(n)
        ]).arrange(RIGHT, buff=0.06)

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 1 — Title
    # ═══════════════════════════════════════════════════════════════════════
    def s01_title(self):
        title    = Text("GPTQ", font_size=96, color=ACCENT1, weight=BOLD)
        subtitle = Text("Generalized Post-Training Quantization",
                        font_size=28, color=WHITE_ish)
        by_line  = Text("Frantar et al., 2022", font_size=20, color=NEUTRAL)
        VGroup(title, subtitle, by_line).arrange(DOWN, buff=0.4)
        line = Line(LEFT * 5, RIGHT * 5, color=ACCENT1, stroke_width=1.5)
        line.next_to(subtitle, DOWN, buff=0.2)
        self.play(FadeIn(title, shift=UP * 0.3))
        self.play(Write(subtitle))
        self.play(Create(line))
        self.play(FadeIn(by_line, shift=UP * 0.1))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 2 — The Quantization Problem
    # ═══════════════════════════════════════════════════════════════════════
    def s02_quant_problem(self):
        self._heading("The Quantization Problem")
        fp32_label = Text("FP32 weights  (32 bits / param)",
                          font_size=22, color=WHITE_ish)
        fp32_row   = self._bit_row(32, ACCENT2)
        fp32_label.to_edge(LEFT, buff=1.2).shift(UP * 1.2)
        fp32_row.next_to(fp32_label, RIGHT, buff=0.4)
        self.play(FadeIn(fp32_label),
                  LaggedStartMap(FadeIn, fp32_row, lag_ratio=0.05))
        int4_label = Text("INT4  weights  ( 4 bits / param)",
                          font_size=22, color=ACCENT3)
        int4_row   = self._bit_row(4, ACCENT3)
        int4_label.next_to(fp32_label, DOWN, buff=0.9, aligned_edge=LEFT)
        int4_row.next_to(int4_label, RIGHT, buff=0.4)
        self.play(FadeIn(int4_label))
        self.play(LaggedStartMap(FadeIn, int4_row, lag_ratio=0.1))
        brace     = Brace(int4_row, DOWN, color=YELLOW_C)
        brace_txt = brace.get_text("8x memory reduction!")
        brace_txt.set_color(YELLOW_C)
        self.play(GrowFromCenter(brace), Write(brace_txt))
        challenge = Text("Challenge: quantisation degrades model quality.",
                         font_size=22, color=ACCENT3).shift(DOWN * 1.8)
        goal      = Text("Goal: minimise accuracy loss after quantisation.",
                         font_size=22, color=ACCENT2)
        goal.next_to(challenge, DOWN, buff=0.35)
        self.play(Write(challenge))
        self.play(Write(goal))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 3 — Quantisation as Rounding
    # ═══════════════════════════════════════════════════════════════════════
    def s03_rounding(self):
        self._heading("Quantisation as Rounding")
        ax = NumberLine(x_range=[-4, 4, 1], length=10, color=NEUTRAL,
                        include_numbers=True, label_direction=DOWN)
        ax.shift(DOWN * 0.3)
        self.play(Create(ax))
        grid_pts = VGroup(*[
            Dot(ax.n2p(v), radius=0.12, color=ACCENT2)
            for v in range(-3, 4)
        ])
        grid_lbl = Text("Quantised levels", font_size=19, color=ACCENT2)
        grid_lbl.next_to(grid_pts, UP, buff=0.5)
        self.play(LaggedStartMap(GrowFromCenter, grid_pts, lag_ratio=0.1),
                  FadeIn(grid_lbl))
        w_val    = 1.72
        cont_pt  = Dot(ax.n2p(w_val), radius=0.13, color=ACCENT3)
        cont_lbl = MathTex(r"w = 1.72", font_size=28, color=ACCENT3)
        cont_lbl.next_to(cont_pt, UP, buff=0.4)
        self.play(GrowFromCenter(cont_pt), Write(cont_lbl))
        q_val    = 2
        quant_pt = Dot(ax.n2p(q_val), radius=0.14, color=YELLOW_C)
        arrow    = Arrow(ax.n2p(w_val), ax.n2p(q_val),
                         buff=0.13, color=YELLOW_C, stroke_width=3)
        q_lbl    = MathTex(r"\hat{w} = 2", font_size=28, color=YELLOW_C)
        q_lbl.next_to(quant_pt, UP, buff=0.4)
        self.play(Create(arrow))
        self.play(GrowFromCenter(quant_pt), Write(q_lbl))
        err_line  = Line(ax.n2p(w_val), ax.n2p(q_val),
                         color=ACCENT4, stroke_width=3)
        err_label = MathTex(r"\epsilon = \hat{w} - w = 0.28",
                            font_size=22, color=ACCENT4)
        err_label.next_to(err_line, DOWN, buff=0.35)
        self.play(Create(err_line), Write(err_label))
        self.wait(1)
        formula = MathTex(
            r"\hat{W} = \operatorname{round}\!\left(\frac{W}{\Delta}\right) \cdot \Delta",
            font_size=32, color=WHITE_ish,
        ).shift(DOWN * 2.3)
        self.play(Write(formula))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 4 — The GPTQ Objective
    # ═══════════════════════════════════════════════════════════════════════
    def s04_objective(self):
        self._heading("The GPTQ Objective")
        body1 = Text("Quantise each layer independently to minimise:",
                     font_size=24, color=WHITE_ish).shift(UP * 1.5)
        self.play(Write(body1))
        eq1 = MathTex(
            r"\underset{\hat{W}}{\arg\min}\;\left\|WX - \hat{W}X\right\|_F^2",
            font_size=42, color=YELLOW_C,
        )
        self.play(Write(eq1))
        items = VGroup(
            VGroup(MathTex(r"W",       font_size=26, color=ACCENT2),
                   Text(": original FP32 weights",  font_size=20, color=WHITE_ish)
                   ).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"\hat{W}", font_size=26, color=ACCENT3),
                   Text(": quantised INT4 weights",  font_size=20, color=WHITE_ish)
                   ).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"X",       font_size=26, color=ACCENT4),
                   Text(": calibration activations", font_size=20, color=WHITE_ish)
                   ).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        items.next_to(eq1, DOWN, buff=0.55)
        self.play(LaggedStartMap(FadeIn, items, lag_ratio=0.3))
        box = RoundedRectangle(width=9, height=1.1, corner_radius=0.15,
                               color=ACCENT1, fill_color=ACCENT1,
                               fill_opacity=0.1).shift(DOWN * 2.7)
        txt = Text(
            "Quantise weights one-by-one, updating remaining weights\n"
            "to compensate for each rounding error.",
            font_size=20, color=WHITE_ish, line_spacing=1.2,
        ).move_to(box)
        self.play(Create(box), Write(txt))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 5 — Hessian & Taylor Expansion
    # ═══════════════════════════════════════════════════════════════════════
    def s05_hessian(self):
        self._heading("Hessian & Error Propagation")
        intro = Text("2nd-order Taylor expansion of the quantisation error:",
                     font_size=23, color=WHITE_ish).shift(UP * 1.8)
        self.play(Write(intro))
        taylor = MathTex(r"E(q) \approx \frac{1}{2}\,\delta w_q^2\,H_{qq}",
                         font_size=44, color=YELLOW_C).shift(UP * 0.5)
        self.play(Write(taylor))
        where = Text("where:", font_size=21, color=NEUTRAL)
        where.shift(DOWN * 0.3).to_edge(LEFT, buff=1.0)
        rows = VGroup(
            VGroup(
                MathTex(r"\delta w_q = \hat{w}_q - w_q",
                        font_size=26, color=ACCENT3),
                Text(": rounding error for weight q",
                     font_size=20, color=WHITE_ish),
            ).arrange(RIGHT, buff=0.2),
            VGroup(
                MathTex(r"H_{qq} = 2(XX^\top)_{qq}",
                        font_size=26, color=ACCENT2),
                Text(": Hessian diagonal entry",
                     font_size=20, color=WHITE_ish),
            ).arrange(RIGHT, buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        rows.next_to(where, RIGHT, buff=0.4).shift(DOWN * 0.15)
        self.play(FadeIn(where), FadeIn(rows))
        comp_lbl = Text("Compensation update for remaining weights:",
                        font_size=22, color=WHITE_ish).shift(DOWN * 2.0)
        comp_eq  = MathTex(
            r"\delta W_{-q} = -\,\frac{w_q - \hat{w}_q}{[H^{-1}]_{qq}}"
            r"\;[H^{-1}]_{-q,\,q}",
            font_size=30, color=ACCENT4,
        ).shift(DOWN * 2.9)
        self.play(Write(comp_lbl))
        self.play(Write(comp_eq))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 6 — Algorithm Steps
    # ═══════════════════════════════════════════════════════════════════════
    def s06_algorithm(self):
        heading = self._heading("GPTQ Algorithm")
        steps = [
            (ACCENT2,  "1", "Compute Hessian  H = 2 XX  on calibration data"),
            (ACCENT4,  "2", "Process weights column by column (left to right)"),
            (YELLOW_C, "3", "Quantise each weight:  w_hat = round( w / D ) * D"),
            (ACCENT3,  "4", "Compute error:  dw = w_hat - w"),
            (ACCENT2,  "5",
             "Update remaining weights via Hessian inverse:\n"
             "   W <- W - dw * (H^-1)[:,q] / H^-1[q,q]"),
            (ACCENT4,  "6",
             "Apply Cholesky decomposition for numerically\n"
             "   stable inverse updates  (GPTQ key trick)"),
        ]
        rows = VGroup()
        for color, num, text in steps:
            circle = Circle(radius=0.22, color=color,
                            fill_color=color, fill_opacity=1)
            num_t  = Text(num, font_size=18, color=BG, weight=BOLD)
            num_t.move_to(circle)
            body   = Text(text, font_size=18, color=WHITE_ish,
                          line_spacing=1.15)
            row    = VGroup(VGroup(circle, num_t), body).arrange(
                RIGHT, buff=0.35, aligned_edge=UP)
            rows.add(row)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.30)
        rows.next_to(heading, DOWN, buff=0.55)
        for row in rows:
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.5)
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 7 — Column-Wise Visualisation
    # ═══════════════════════════════════════════════════════════════════════
    def s07_visualisation(self):
        self._heading("Column-by-Column Quantisation")
        n_rows, n_cols = 4, 6
        cells = {}
        grid  = VGroup()
        for r in range(n_rows):
            for c in range(n_cols):
                sq = Square(side_length=0.65, color=NEUTRAL,
                            fill_color="#1A2233", fill_opacity=1,
                            stroke_width=1.2)
                cells[(r, c)] = sq
                grid.add(sq)
        grid.arrange_in_grid(rows=n_rows, cols=n_cols, buff=0.08)
        grid.shift(DOWN * 0.3)
        self.play(Create(grid))
        col_label = Text("Columns quantised one by one  -->",
                         font_size=18, color=NEUTRAL)
        col_label.next_to(grid, DOWN, buff=0.25)
        self.play(FadeIn(col_label))
        for c in range(n_cols):
            self.play(
                *[cells[(r, c)].animate.set_fill(ACCENT3, opacity=0.7)
                  for r in range(n_rows)],
                run_time=0.3,
            )
            self.play(
                *[cells[(r, c)].animate.set_fill(ACCENT2, opacity=0.85)
                  for r in range(n_rows)],
                run_time=0.25,
            )
            if c < n_cols - 1:
                arrow = Arrow(
                    cells[(1, c)].get_right(),
                    cells[(1, c + 1)].get_left(),
                    buff=0.05, color=ACCENT4, stroke_width=2.5,
                )
                self.play(GrowArrow(arrow), run_time=0.2)
                self.play(FadeOut(arrow), run_time=0.15)
        done = Text("All weights quantised!", font_size=24,
                    color=ACCENT2, weight=BOLD)
        done.next_to(grid, UP, buff=0.35)
        self.play(Write(done))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 8 — Cholesky Trick
    # ═══════════════════════════════════════════════════════════════════════
    def s08_cholesky(self):
        self._heading("The Cholesky Trick")
        prob = Text(
            "Naively recomputing H-inverse after each column is O(n^3) per step!",
            font_size=21, color=ACCENT3,
        ).shift(UP * 1.8)
        self.play(Write(prob))
        sol = Text("GPTQ: pre-compute once using Cholesky decomposition",
                   font_size=21, color=ACCENT2).shift(UP * 1.05)
        self.play(Write(sol))
        chol = MathTex(
            r"H^{-1} = (LL^\top)^{-1} = L^{-\top} L^{-1}",
            font_size=36, color=YELLOW_C,
        ).shift(UP * 0.1)
        self.play(Write(chol))
        table = Table(
            [["O(n^3) per step", "O(n^2) per step"],
             ["Poor",            "High"],
             ["O(n^4) total",    "O(n^3) total"]],
            col_labels=[Text("Naive",         font_size=18),
                        Text("GPTQ Cholesky", font_size=18)],
            row_labels=[Text("Per-col update",      font_size=17),
                        Text("Numerical stability",  font_size=17),
                        Text("Total complexity",     font_size=17)],
            include_outer_lines=True,
            line_config={"color": NEUTRAL, "stroke_width": 1},
            element_to_mobject_config={"font_size": 17},
        ).shift(DOWN * 1.85).scale(0.88)
        for r in range(1, 4):
            table.get_entries((r, 2)).set_color(ACCENT2)
        self.play(Create(table), run_time=1.5)
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 9 — Performance Results
    # ═══════════════════════════════════════════════════════════════════════
    def s09_results(self):
        self._heading("Perplexity Results (WikiText2)")
        models    = ["OPT-6.7B", "OPT-30B", "BLOOM-176B", "GPT-J-6B"]
        fp16_ppl  = [10.86, 9.56, 8.11, 11.21]
        gptq4_ppl = [11.38, 9.94, 8.68, 12.24]
        ax = Axes(
            x_range=[0, 4.5, 1],
            y_range=[7, 14, 1],
            x_length=9,
            y_length=4.5,
            axis_config={"color": NEUTRAL, "include_tip": False},
            y_axis_config={"include_numbers": True},
        ).shift(DOWN * 0.6)
        y_label = Text("Perplexity (lower is better)", font_size=16,
                       color=NEUTRAL)
        y_label.next_to(ax, LEFT, buff=0.1).rotate(PI / 2)
        self.play(Create(ax), FadeIn(y_label))
        bar_w    = 0.25
        x_ticks  = [0.6, 1.6, 2.6, 3.6]
        fp_bars  = VGroup()
        gp_bars  = VGroup()
        x_labels = VGroup()
        for x, fp, gp, name in zip(x_ticks, fp16_ppl, gptq4_ppl, models):
            b1 = Rectangle(
                width=bar_w,
                height=ax.y_length * (fp - 7) / 7,
                fill_color=ACCENT2, fill_opacity=0.85, stroke_width=0,
            ).next_to(ax.c2p(x - bar_w / 2, 7), UP, buff=0)
            b2 = Rectangle(
                width=bar_w,
                height=ax.y_length * (gp - 7) / 7,
                fill_color=ACCENT3, fill_opacity=0.85, stroke_width=0,
            ).next_to(ax.c2p(x + bar_w / 2, 7), UP, buff=0)
            lbl = Text(name, font_size=14, color=WHITE_ish)
            lbl.next_to(ax.c2p(x, 7), DOWN, buff=0.1)
            fp_bars.add(b1)
            gp_bars.add(b2)
            x_labels.add(lbl)
        self.play(LaggedStartMap(GrowFromEdge, fp_bars,
                  edge=DOWN, lag_ratio=0.2))
        self.play(LaggedStartMap(GrowFromEdge, gp_bars,
                  edge=DOWN, lag_ratio=0.2))
        self.play(LaggedStartMap(FadeIn, x_labels, lag_ratio=0.15))
        leg = VGroup(
            VGroup(Square(0.2, fill_color=ACCENT2, fill_opacity=0.9,
                          stroke_width=0),
                   Text("FP16 baseline", font_size=18,
                        color=WHITE_ish)).arrange(RIGHT, buff=0.15),
            VGroup(Square(0.2, fill_color=ACCENT3, fill_opacity=0.9,
                          stroke_width=0),
                   Text("GPTQ INT4", font_size=18,
                        color=WHITE_ish)).arrange(RIGHT, buff=0.15),
        ).arrange(RIGHT, buff=0.6)
        leg.to_edge(RIGHT, buff=1.0).shift(UP * 2.0)
        self.play(FadeIn(leg))
        note = Text("~3-8% perplexity increase for 8x compression",
                    font_size=19, color=YELLOW_C).to_edge(DOWN, buff=0.35)
        self.play(Write(note))
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 10 — Comparison Table
    # ═══════════════════════════════════════════════════════════════════════
    def s10_comparison(self):
        self._heading("GPTQ vs Other Methods")
        table = Table(
            [["None",             "Fast",  "Poor"],
             ["128 samples",      "~4 h",  "Good"],
             ["Activation stats", "~1 h",  "Good"],
             ["Activation stats", "~1 h",  "Good"]],
            col_labels=[
                Text("Calibration", font_size=19, weight=BOLD, color=ACCENT1),
                Text("Speed",       font_size=19, weight=BOLD, color=ACCENT1),
                Text("Accuracy",    font_size=19, weight=BOLD, color=ACCENT1),
            ],
            row_labels=[
                Text("RTN",         font_size=19, color=WHITE_ish),
                Text("GPTQ",        font_size=19, color=WHITE_ish),
                Text("AWQ",         font_size=19, color=WHITE_ish),
                Text("SmoothQuant", font_size=19, color=WHITE_ish),
            ],
            include_outer_lines=True,
            line_config={"color": NEUTRAL, "stroke_width": 1},
            element_to_mobject_config={"font_size": 18},
        ).scale(0.88)
        for c in range(1, 4):
            table.get_entries((2, c)).set_color(YELLOW_C)
        self.play(Create(table), run_time=1.8)
        self._outro()

    # ═══════════════════════════════════════════════════════════════════════
    # SCENE 11 — Summary
    # ═══════════════════════════════════════════════════════════════════════
    def s11_summary(self):
        heading = self._heading("GPTQ -- Key Takeaways")
        takeaways = [
            (ACCENT2,  "Post-training: no retraining needed."),
            (ACCENT4,  "Layer-wise error minimisation using 2nd-order info."),
            (YELLOW_C, "Cholesky trick: O(n^3) instead of O(n^4)."),
            (ACCENT3,  "8x compression with < 5% perplexity loss."),
            (ACCENT2,  "Enabled 175B-param models on a single GPU."),
            (ACCENT4,  "Foundation for LLM.int8(), AWQ, and beyond."),
        ]
        rows = VGroup()
        for color, text in takeaways:
            dot  = Dot(radius=0.1, color=color)
            line = Text(text, font_size=22, color=WHITE_ish)
            rows.add(VGroup(dot, line).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.38)
        rows.next_to(heading, DOWN, buff=0.6)
        for row in rows:
            self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.45)
        self.wait(2)
        self.play(FadeOut(rows))
        end = VGroup(
            Text("GPTQ", font_size=80, color=ACCENT1, weight=BOLD),
            Text("Practical INT4 quantization for large language models",
                 font_size=24, color=WHITE_ish),
        ).arrange(DOWN, buff=0.4).move_to(ORIGIN)
        self.play(FadeIn(end, shift=UP * 0.3))
        self.wait(3)
        self.play(FadeOut(end), FadeOut(heading))
