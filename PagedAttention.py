import marimo

__generated_with = "0.23.0"
app = marimo.App(
    width="medium",
    layout_file="layouts/PagedAttention.slides.json",
)


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    # ── Cell: Title slide ─────────────────────────────────────────
    mo.md("""
    # PagedAttention & vLLM
    ### How OS-inspired memory management transformed LLM serving

    ---
    """)
    return


@app.cell
def _(mo):
    # ── Cell: Section 1 — The Problem ────────────────────────────
    mo.md("""
    ## The Problem: KV Cache Memory

    During inference, every token in a sequence needs to store its
    **Key** and **Value** tensors — collectively the *KV cache*.

    For a sequence of max length $L$, with $h$ heads and dimension $d$,
    the memory cost is:

    $$\text{KV Cache} = 2 \cdot L \cdot h \cdot d \cdot \text{bytes}$$

    This is reserved **upfront** — regardless of how long the sequence
    actually turns out to be.
    """)
    return


@app.cell
def _(mo):
    mo.image("media/videos/main/720p30/Fragmentation_ManimCE_v0.20.1.gif")
    return


@app.cell
def _(mo):
    # ── Cell: Section 2 — The OS Analogy ─────────────────────────
    mo.md("""
    ## The Key Insight: Paging

    Operating systems solved this exact problem decades ago.
    Virtual memory lets processes *think* they have contiguous memory
    while the OS maps pages to arbitrary physical frames.

    PagedAttention applies the same idea to the KV cache.
    """)
    return


@app.cell
def _(mo):
    mo.image("media/videos/main/720p30/OSPagingAnalogy_ManimCE_v0.20.1.gif")
    return


@app.cell
def _(mo):
    # ── Cell: Section 3 — Block Table ────────────────────────────
    mo.md("""
    ## Block Tables in PagedAttention

    Each sequence gets a **block table** — a mapping from
    virtual KV blocks to physical KV blocks.

    - Block size $B$ is a fixed hyperparameter (typically 16)
    - Physical blocks are allocated **on demand**, not upfront
    - Multiple sequences can share physical blocks (prefix caching)
    """)
    return


@app.cell
def _(mo):
    mo.image("media/videos/main/720p30/BlockTableWalkthrough_ManimCE_v0.20.1.gif")
    return


@app.cell
def _(mo):
    # ── Cell: Section 4 — Continuous Batching ────────────────────
    mo.md("""
    ## Continuous Batching

    Because memory is now flexible, the scheduler can
    **add new requests mid-batch** the moment a slot frees up.

    Static batching waits for the entire batch to finish.
    Continuous batching never lets a GPU slot go idle.
    """)
    return


@app.cell
def _(mo):
    mo.image("media/videos/main/720p30/ContinuousBatching_ManimCE_v0.20.1.gif")
    return


@app.cell
def _(mo):
    # ── Cell: Section 5 — Benchmarks ─────────────────────────────
    mo.md("""
    ## Throughput Gains

    From the vLLM paper (Kwon et al., 2023):

    | System        | Throughput (req/s) |
    |---------------|--------------------|
    | HuggingFace   | 1x (baseline)      |
    | TGI           | ~1.5x              |
    | **vLLM**      | **2.2x — 3.5x**    |

    Gains are larger with **longer sequences** and **higher request rates**
    — exactly the production serving regime.
    """)
    return


@app.cell
def _(mo):
    # ── Cell: Interactive — fragmentation estimator ───────────────
    max_len   = mo.ui.slider(8, 128, value=32,  label="Max sequence length")
    actual    = mo.ui.slider(1, 128, value=10,  label="Actual tokens generated")
    mo.hstack([max_len, actual])
    return actual, max_len


@app.cell
def _(actual, max_len, mo):
    waste = (max_len.value - min(actual.value, max_len.value)) / max_len.value
    mo.md(f"""
    **Wasted KV cache:** `{waste:.1%}` of reserved memory goes unused.

    With PagedAttention and block size 16, waste is at most
    `{16 / max_len.value:.1%}` (last partial block only).
    """)
    return


@app.cell
def _(mo):
    # ── Cell: Section 6 — Limitations ────────────────────────────
    mo.md("""
    ## Limitations & Open Questions

    - **Internal fragmentation** — the last block of each sequence
      is partially filled. Smaller block size reduces waste but
      increases block table overhead.
    - **Block size tuning** — optimal block size depends on
      sequence length distribution of your workload.
    - **Multi-GPU** — tensor parallelism requires coordinating
      block tables across devices.
    - **Prefix caching** — sharing physical blocks between sequences
      requires copy-on-write, adding complexity.
    """)
    return


@app.cell
def _(mo):
    # ── Cell: References ──────────────────────────────────────────
    mo.md("""
    ## References

    - Kwon et al., *Efficient Memory Management for Large Language Model
      Serving with PagedAttention*, SOSP 2023
    - [vLLM GitHub](https://github.com/vllm-project/vllm)
    - [vLLM Blog Post](https://blog.vllm.ai/2023/06/20/vllm.html)
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
