from manim import *

FREE_COLOR = GRAY
USED_COLOR = GREEN
WASTED_COLOR = RED
ALLOC_COLOR = BLUE

TOTAL = 8.0


class Fragmentation(Scene):
    def construct(self):
        cells = self.empty_memory(25)
        self.sequence_arrives(cells[:10])
        self.sequence_arrives(cells[10:20], fill_cells=2, seq_name="B")
        self.sequence_arrives(cells[20:25], fill_cells=1, seq_name="C")
        self.show_wasted_percentage()
        self.punchline(cells)

    def empty_memory(self, n_cells=10):
        text = Text("GPU Memory (KV Cache)").shift(UP)
        cells = self.make_memory_row(n_cells).shift(DOWN)
        self.add(cells, text)
        return cells

    def sequence_arrives(self, cells, fill_cells=6, seq_name="A"):
        text = Text(f"Sequence {seq_name} arrives").to_edge(UP)
        self.add(text)
        self.play(self.allocate(cells, BLUE))
        self.wait(1)
        self.play(self.allocate(cells[:fill_cells], GREEN))
        self.wait(1)
        self.play(self.allocate(cells[fill_cells:], RED))
        self.wait(1)
        seq_label = self.label_sequence(cells, f"Seq {seq_name}")
        wasted_cells = cells[fill_cells:]
        brace = Brace(wasted_cells, DOWN)
        label = brace.get_text("Wasted")
        self.play(GrowFromCenter(brace), Write(label))
        self.play(FadeOut(text))
        return seq_label

    def label_sequence(self, cells, name):
        label = Text(name, font_size=20).next_to(cells, UP, buff=0.15)
        self.play(FadeIn(label))
        return label  # return so you can FadeOut later if needed

    def show_wasted_percentage(self):
        text = Tex(
            r"Wasted Memory : $\displaystyle \frac{4 + 8 + 4}{25}$ = 64\%"
        ).to_edge(UP)
        self.play(Write(text))
        self.wait(1)
        self.play(FadeOut(text))

    def make_memory_row(self, n_cells: int, cell_width=0.4, cell_height=0.4):
        cells = VGroup(
            *[Rectangle(width=cell_width, height=cell_height) for _ in range(n_cells)]
        )
        cells.arrange(RIGHT, buff=0.05)
        return cells

    def allocate(self, cells, color):
        return LaggedStart(
            *[cell.animate.set_fill(color, opacity=0.5) for cell in cells],
            lag_ratio=0.1,
        )

    def punchline(self, cells):
        cross = Cross(cells)  # big red X over the group
        msg = Text("Seq D cannot fit!", font_size=28, color=RED).to_edge(DOWN)
        self.play(Create(cross), Write(msg))
        self.wait(2)


class OSPagingAnalogy(Scene):

    # ── data ──────────────────────────────────────────────────────────────
    PAGE_TO_FRAME_MAP = [(0, 2), (1, 3), (2, 1), (3, 5)]
    OS_ANGLES         = [PI / 3, PI / 4, -PI / 3, PI / 4]
    KV_ANGLES         = [-PI / 3, -PI / 4, PI / 3, -PI / 4]

    # ── entry point ───────────────────────────────────────────────────────
    def construct(self):
        # 1. separator — establishes the two-panel frame upfront
        separator = self.build_separator()
        self.play(Create(separator))

        # 2. build both sides (columns + headers), don't animate yet
        os_side = self.build_os_side()
        kv_side = self.build_kv_side()

        # 3. both virtual columns appear simultaneously
        self.play(
            *self.create_column_anims(os_side["virtual_col"], os_side["virtual_txt"]),
            *self.create_column_anims(kv_side["virtual_col"], kv_side["virtual_txt"]),
        )

        # 4. both physical columns appear simultaneously
        self.play(
            *self.create_column_anims(os_side["physical_col"], os_side["physical_txt"]),
            *self.create_column_anims(kv_side["physical_col"], kv_side["physical_txt"]),
        )

        # 5. headers for all four columns
        self.play(
            Write(os_side["virtual_header"]),
            Write(os_side["physical_header"]),
            Write(kv_side["virtual_header"]),
            Write(kv_side["physical_header"]),
        )

        # 6. OS arrows — left side resolves first
        self.play(self.build_arrows(
            os_side["virtual_col"], os_side["physical_col"],
            self.PAGE_TO_FRAME_MAP, self.OS_ANGLES,
            start_anchor="get_right", end_anchor="get_left", color=YELLOW,
        ))
        self.wait(1)

        # 7. KV arrows — right side mirrors
        self.play(self.build_arrows(
            kv_side["virtual_col"], kv_side["physical_col"],
            self.PAGE_TO_FRAME_MAP, self.KV_ANGLES,
            start_anchor="get_left", end_anchor="get_right", color=GOLD,
        ))
        self.wait(1)

        # 8. punchline
        punchline = Tex(
            r"\textbf{Same idea. Different domain.}", color=BLUE
        ).to_edge(DOWN)
        self.play(Write(punchline))
        self.wait(1)
        self.play(FadeOut(punchline))

    # ── side builders ─────────────────────────────────────────────────────
    def build_os_side(self):
        v_col, v_txt = self.make_block_column(
            6, ["Page 0", "Page 1", "Page 2", "Page 3", "...", "Page 100"], BLUE
        )
        v_col.to_edge(LEFT)
        self._align_texts(v_txt, v_col)

        p_col, p_txt = self.make_block_column(
            6, ["Frame 0", "Frame 1", "Frame 2", "Frame 3", "...", "Frame 30"], GREEN
        )
        p_col.next_to(v_col, RIGHT, buff=1.5)
        self._align_texts(p_txt, p_col)

        return {
            "virtual_col":     v_col,
            "virtual_txt":     v_txt,
            "virtual_header":  self.create_header("Virtual Memory", v_col),
            "physical_col":    p_col,
            "physical_txt":    p_txt,
            "physical_header": self.create_header("Physical Memory", p_col),
        }

    def build_kv_side(self):
        v_col, v_txt = self.make_block_column(
            6, ["vBlock 0", "vBlock 1", "vBlock 2", "vBlock 3", "...", "vBlock 100"], BLUE
        )
        v_col.to_edge(RIGHT)
        self._align_texts(v_txt, v_col)

        p_col, p_txt = self.make_block_column(
            6, ["pBlock 0", "pBlock 1", "pBlock 2", "pBlock 3", "...", "pBlock 30"], GREEN
        )
        p_col.next_to(v_col, LEFT, buff=1.5)
        self._align_texts(p_txt, p_col)

        return {
            "virtual_col":     v_col,
            "virtual_txt":     v_txt,
            "virtual_header":  self.create_header("Virtual Blocks", v_col),
            "physical_col":    p_col,
            "physical_txt":    p_txt,
            "physical_header": self.create_header("Physical Blocks", p_col),
        }

    # ── animation helpers ─────────────────────────────────────────────────
    def create_column_anims(self, col, texts):
        return [
            *[Create(cell) for cell in col],
            *[Write(txt)   for txt  in texts],
        ]

    def build_arrows(self, src_col, dst_col, mapping, angles,
                     start_anchor, end_anchor, color):
        return AnimationGroup(
            *[
                Create(CurvedArrow(
                    getattr(src_col[page], start_anchor)(),
                    getattr(dst_col[frame], end_anchor)(),
                    angle=angles[i],
                    color=color,
                ))
                for i, (page, frame) in enumerate(mapping)
            ],
            lag_ratio=0.5,
        )

    # ── primitives ────────────────────────────────────────────────────────
    def build_separator(self):
        sep = DashedLine(UP * 3, DOWN * 3, color=GRAY)
        sep.move_to(ORIGIN)
        return sep

    def make_block_column(self, n_blocks, labels, color):
        blocks = VGroup(
            *[Rectangle(width=1.8, height=0.55) for _ in range(n_blocks)]
        )
        blocks.arrange(DOWN, buff=0.1)
        texts = []
        for block, label in zip(blocks, labels):
            block.set_fill(color, opacity=0.3)
            texts.append(Tex(label, font_size=18).move_to(block))
        return blocks, VGroup(*texts)

    def create_header(self, header_text, column, buff=0.3):
        return Text(header_text, font_size=24, color=WHITE).next_to(
            column, UP, buff=buff
        )

    def _align_texts(self, texts, col):
        for txt, cell in zip(texts, col):
            txt.move_to(cell)

class BlockTableWalkthrough(Scene):

    BLOCK_SIZE = 4
    TOKENS = 12
    # physical block index each virtual block maps to
    SEQ_A_MAP = {0: 3, 1: 7, 2: 1}
    SEQ_B_MAP = {0: 5, 1: 0, 2: 6}
    TOTAL_PHYSICAL = 10

    # ── entry point ───────────────────────────────────────────────────────
    def construct(self):
        # 1. Physical memory row at the bottom
        mem_cells, mem_label = self.build_physical_memory()
        self.play(FadeIn(mem_label), Create(mem_cells))
        self.wait(0.5)

        # 2. Seq A — sequence box + block table
        seq_a_box, seq_a_title = self.build_sequence_box("Sequence A", LEFT * 5.0 + UP * 1.2)
        table_a, t_a_header    = self.build_block_table(LEFT * 1.8 + UP * 1.2)
        self.play(
            Create(seq_a_box), Write(seq_a_title),
            FadeIn(t_a_header),
        )

        # 3. Tokens arrive, blocks allocate
        token_count = 0
        token_dots  = VGroup()
        for vblock_idx, pblock_idx in self.SEQ_A_MAP.items():
            # fill one block's worth of tokens
            for _ in range(self.BLOCK_SIZE):
                dot = self.make_token_dot(seq_a_box, token_count)
                self.play(FadeIn(dot), run_time=0.2)
                token_dots.add(dot)
                token_count += 1

            # allocate: table row + physical block simultaneously
            row  = self.make_table_row(table_a, t_a_header, vblock_idx, pblock_idx)
            cell = mem_cells[pblock_idx]
            self.play(
                FadeIn(row),
                cell.animate.set_fill(BLUE, opacity=0.6),
                Flash(cell, color=YELLOW, flash_radius=0.25),
                run_time=0.6,
            )
            self.wait(0.4)

        self.wait(1)

        # 4. Seq B arrives — new box, new table, shares same physical pool
        seq_b_box, seq_b_title = self.build_sequence_box("Sequence B", RIGHT * 5.0 + DOWN * 1)
        table_b, t_b_header    = self.build_block_table(RIGHT * 1.8 + DOWN * 1, header_color=GOLD)
        self.play(
            Create(seq_b_box), Write(seq_b_title),
            FadeIn(t_b_header),
        )

        token_count = 0
        for vblock_idx, pblock_idx in self.SEQ_B_MAP.items():
            for _ in range(self.BLOCK_SIZE):
                dot = self.make_token_dot(seq_b_box, token_count, color=GOLD)
                self.play(FadeIn(dot), run_time=0.2)
                token_count += 1

            row  = self.make_table_row(table_b, t_b_header, vblock_idx, pblock_idx,
                                        row_color=GOLD)
            cell = mem_cells[pblock_idx]
            self.play(
                FadeIn(row),
                cell.animate.set_fill(GOLD, opacity=0.6),
                Flash(cell, color=WHITE, flash_radius=0.25),
                run_time=0.6,
            )
            self.wait(0.4)

        self.wait(1)

        # 5. Punchline — highlight interleaving in physical memory
        punchline = Text(
            "Non-contiguous physical blocks. Zero waste.",
            font_size=24, color=GREEN
        ).to_edge(UP)
        self.play(
            Indicate(mem_cells, color=GREEN, scale_factor=1.05),
            Write(punchline),
        )
        self.wait(2)
        self.play(FadeOut(punchline))

    # ── layout builders ───────────────────────────────────────────────────
    def build_physical_memory(self):
        cells = VGroup(
            *[Rectangle(width=0.5, height=0.4) for _ in range(self.TOTAL_PHYSICAL)]
        )
        cells.arrange(RIGHT, buff=0.08)
        cells.to_edge(DOWN, buff=0.5)
        for cell in cells:
            cell.set_fill(GRAY, opacity=0.2)

        label = Text("Physical KV Memory", font_size=20)\
                    .next_to(cells, UP, buff=0.15)
        return cells, label

    def build_sequence_box(self, label, position):
        box   = Rectangle(width=3.2, height=1.4)
        box.move_to(position)
        title = Text(label, font_size=20).next_to(box, UP, buff=0.1)
        return box, title

    def build_block_table(self, position, header_color=BLUE):
        """Returns (table_group, header_group). Table is empty — rows added later."""
        col_w, row_h = 1.5, 0.42

        # two header cells
        h1 = Rectangle(width=col_w, height=row_h).set_fill(header_color, opacity=0.4)
        h2 = Rectangle(width=col_w, height=row_h).set_fill(header_color, opacity=0.4)
        VGroup(h1, h2).arrange(RIGHT, buff=0).move_to(position)

        t1 = Text("vBlock", font_size=16).move_to(h1)
        t2 = Text("pBlock", font_size=16).move_to(h2)

        header = VGroup(h1, h2, t1, t2)
        # store geometry so add_table_row can align under it
        header.col_w  = col_w
        header.row_h  = row_h
        header.anchor = h1  # left cell for alignment reference
        return VGroup(), header   # empty table body, header separate

    def make_table_row(self, table, header, vblock_idx, pblock_idx,
                    row_color=BLUE):
        col_w = 1.5
        row_h = 0.42

        c1 = Rectangle(width=col_w, height=row_h).set_fill(row_color, opacity=0.2)
        c2 = Rectangle(width=col_w, height=row_h).set_fill(row_color, opacity=0.2)
        VGroup(c1, c2).arrange(RIGHT, buff=0)

        t1 = Text(f"vBlock {vblock_idx}", font_size=15).move_to(c1)
        t2 = Text(f"pBlock {pblock_idx}", font_size=15).move_to(c2)

        row = VGroup(c1, c2, t1, t2)

        # ← anchor to header on first row, last row otherwise
        if len(table) == 0:
            row.next_to(header, DOWN, buff=0.02)   # ← was: next_to(table, ...)
        else:
            row.next_to(table[-1], DOWN, buff=0.02)

        table.add(row)
        return row

    # ── token dot helper ──────────────────────────────────────────────────
    def make_token_dot(self, seq_box, token_index, color=BLUE):
        """Place a small dot inside the sequence box left-to-right."""
        dot = Circle(radius=0.12).set_fill(color, opacity=0.7).set_stroke(width=0)
        cols    = 8
        col_idx = token_index % cols
        row_idx = token_index // cols
        # distribute inside box
        x = seq_box.get_left()[0] + 0.3 + col_idx * 0.35
        y = seq_box.get_top()[1]  - 0.3 - row_idx * 0.4
        dot.move_to([x, y, 0])
        return dot

def early_stop(frac):
    return lambda t: min(t / frac, 1.0)


from manim import *

TOTAL = 3.0

def early_stop(frac):
    return lambda t: min(t / frac, 1.0)


class ContinuousBatching(Scene):

    STATIC_SLOT_WIDTH = 3.2
    CONT_SLOT_WIDTH   = 4.0
    SLOT_HEIGHT       = 0.45
    SLOT_BUFF         = 0.5

    STATIC_REQS = [
        ("Req A", 1.0,  BLUE),
        ("Req B", 0.55, GREEN),
        ("Req C", 0.25, TEAL),
    ]
    CONTINUOUS_REQS = [
        ("Req A", 1.0,  BLUE),
        ("Req B", 0.55, GREEN),
        ("Req C", 0.25, TEAL),
    ]
    REPLACEMENTS = [
        ("Req D", 0.4,  PURPLE),
        ("Req E", 0.6,  MAROON),
        ("Req F", 0.5,  ORANGE),
    ]

    def construct(self):
        # ── Act 1: Static Batching ────────────────────────────────────────
        static_title = Text("Static Batching", font_size=28, color=RED)\
                           .move_to(LEFT * 3.5 + UP * 3.0)
        self.play(Write(static_title))

        static_slots = self.build_slots(
            self.STATIC_REQS,
            origin=LEFT * 3.5 + UP * 1.2,
            slot_width=self.STATIC_SLOT_WIDTH,
        )
        self.play(
            *[FadeIn(s["container"]) for s in static_slots],
            *[Write(s["label"])      for s in static_slots],
        )
        self.wait(0.3)

        # all start together, each finishes proportionally early
        self.play(
            *[
                s["bar"].animate(
                    rate_func=early_stop(s["fill_frac"]),
                )
                .set_fill(s["color"], opacity=0.7)
                .stretch_to_fit_width(self.STATIC_SLOT_WIDTH * s["fill_frac"])
                .align_to(s["container"], LEFT)
                for s in static_slots
            ],
            run_time=TOTAL,
        )
        self.wait(0.5)

        idle_rect = SurroundingRectangle(
            VGroup(*[s["container"] for s in static_slots]),
            color=RED, buff=0.12,
        )
        idle_text = Text("GPU idles — waiting for ALL to finish",
                         font_size=18, color=RED)\
                        .next_to(idle_rect, DOWN, buff=0.18)
        self.play(Create(idle_rect), Write(idle_text))
        self.wait(1.5)
        self.play(FadeOut(idle_rect), FadeOut(idle_text))

        # ── Divider ───────────────────────────────────────────────────────
        divider = DashedLine(UP * 3.2, DOWN * 3.2, color=GRAY).move_to(ORIGIN)
        self.play(Create(divider))

        # ── Act 2: Continuous Batching ────────────────────────────────────
        cont_title = Text("Continuous Batching", font_size=28, color=GREEN)\
                         .move_to(RIGHT * 3.5 + UP * 3.0)
        self.play(Write(cont_title))

        cont_slots = self.build_slots(
            self.CONTINUOUS_REQS,
            origin=RIGHT * 3.2 + UP * 1.2,
            slot_width=self.CONT_SLOT_WIDTH,
        )
        self.play(
            *[FadeIn(s["container"]) for s in cont_slots],
            *[Write(s["label"])      for s in cont_slots],
        )
        self.wait(0.3)

        # build all rep_bars upfront so Succession can reference them
        rep_bars   = []
        rep_labels = []
        for slot, (label_str, rep_frac, rep_color) in \
                zip(cont_slots, self.REPLACEMENTS):
            rb = Rectangle(width=0.01, height=self.SLOT_HEIGHT * 0.7)\
                     .set_fill(rep_color, opacity=0.0)\
                     .align_to(slot["container"], LEFT)\
                     .set_y(slot["container"].get_y())
            rl = Text(label_str, font_size=18)\
                     .next_to(slot["container"], LEFT, buff=0.15)
            self.add(rb)
            rep_bars.append(rb)
            rep_labels.append(rl)

        # one self.play — each slot runs its own Succession simultaneously
        self.play(
            *[
                self.make_slot_succession(
                    slot, rep, rep_bar, rep_label,
                )
                for slot, rep, rep_bar, rep_label in zip(
                    cont_slots, self.REPLACEMENTS, rep_bars, rep_labels
                )
            ],
            run_time=TOTAL,
        )
        self.wait(1)

        # ── Act 3: Punchline ──────────────────────────────────────────────
        punchline = Text(
            "Continuous batching keeps every GPU slot busy.",
            font_size=22, color=GREEN,
        ).to_edge(DOWN, buff=0.5)
        self.play(Write(punchline))
        self.wait(2)
        self.play(FadeOut(punchline))

    # ── builders ──────────────────────────────────────────────────────────
    def build_slots(self, requests, origin, slot_width):
        slots = []
        for i, (label_str, fill_frac, color) in enumerate(requests):
            pos = origin + DOWN * i * (self.SLOT_HEIGHT + self.SLOT_BUFF)

            container = Rectangle(width=slot_width, height=self.SLOT_HEIGHT)\
                            .set_fill(GRAY, opacity=0.15)\
                            .move_to(pos)

            bar = Rectangle(width=0.01, height=self.SLOT_HEIGHT * 0.7)\
                      .set_fill(color, opacity=0.0)\
                      .align_to(container, LEFT)\
                      .set_y(container.get_y())

            label = Text(label_str, font_size=18)\
                        .next_to(container, LEFT, buff=0.15)

            slots.append({
                "container": container,
                "bar":       bar,
                "label":     label,
                "fill_frac": fill_frac,
                "color":     color,
            })
        return slots

    def make_slot_succession(self, slot, replacement, rep_bar, rep_label):
        label_str, rep_frac, rep_color = replacement
        orig_time = slot["fill_frac"] * TOTAL
        rem_time  = max(TOTAL - orig_time, 0.1)

        return Succession(
            # 1. original bar fills for its proportional duration
            slot["bar"].animate(run_time=orig_time)
                .set_fill(slot["color"], opacity=0.7)
                .stretch_to_fit_width(self.CONT_SLOT_WIDTH * slot["fill_frac"])
                .align_to(slot["container"], LEFT),
            # 2. instant swap — old out, new in
            AnimationGroup(
                FadeOut(slot["bar"],   run_time=0.4),
                FadeOut(slot["label"], run_time=0.4),
                FadeIn(rep_bar,        run_time=0.4),
                FadeIn(rep_label,      run_time=0.4),
            ),
            # 3. replacement bar fills with remaining time
            rep_bar.animate(run_time=rem_time)
                .set_fill(rep_color, opacity=0.7)
                .stretch_to_fit_width(self.CONT_SLOT_WIDTH * rep_frac)
                .align_to(slot["container"], LEFT),
        )