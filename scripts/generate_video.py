"""
PhoenixAI — Video Generator
Female neural voice (en-US-JennyNeural) + MoviePy + PIL
Usage: python generate_video.py
Output: PhoenixAI_Demo.mp4

Dependencies:
    pip install edge-tts moviepy Pillow
"""

import asyncio
import os
import sys
import textwrap
import tempfile
import shutil

# ─── Colour palette (RGB tuples for PIL) ──────────────────────────────────────
BG_COL      = (0,   30,  43)    # #001E2B
GREEN_COL   = (0,   237, 100)   # #00ED64
WHITE_COL   = (255, 255, 255)
MUTED_COL   = (184, 196, 194)   # #B8C4C2
DARK_GREEN  = (0,   104, 77)
CARD_COL    = (0,   42,  56)    # slightly lighter than BG

W, H = 1920, 1080

# ─── Scene definitions ────────────────────────────────────────────────────────
SCENES = [
    {
        "id": 1,
        "duration": 8,
        "title": "🔥 PhoenixAI",
        "content": [
            "Agentic Legacy System DNA Extractor",
            "& Shadow Migration Platform",
            "",
            "MongoDB & Accenture Hackathon 2026",
            "Track 1: Application Modernization with Agentic AI",
        ],
        "narration": (
            "Introducing PhoenixAI — the world's first agentic legacy system DNA extractor "
            "and shadow migration platform, built for the MongoDB and Accenture Hackathon 2026."
        ),
    },
    {
        "id": 2,
        "duration": 22,
        "title": "The $3 Trillion Problem",
        "content": [
            "$3 Trillion — Business logic locked in COBOL mainframes",
            "70% — Modernization projects that fail",
            "$8.2M — Average cost per system migration",
            "3–5 Years — Average migration timeline",
            "",
            "\"The last COBOL programmer retired.",
            " The knowledge walked out with him.\"",
        ],
        "narration": (
            "Three trillion dollars of critical business logic runs on COBOL mainframes today. "
            "Seventy percent of modernization projects fail. The average cost? Eight point two million dollars. "
            "And the average timeline? Three to five years. But here's the real problem — it's not the cost "
            "that stops companies from modernizing. It's the fear of getting it wrong."
        ),
    },
    {
        "id": 3,
        "duration": 20,
        "title": "It's Not the Cost. It's the Fear.",
        "content": [
            "A payroll system processing $500M/month cannot be wrong by even 1%",
            "One miscalculated tax = compliance violation + lawsuit",
            "One wrong overtime rate = union dispute",
            "No test suite. No documentation. No one who understands it.",
            "",
            "Companies don't modernize because they cannot",
            "prove the new system behaves identically.",
        ],
        "narration": (
            "Imagine a payroll system processing five hundred million dollars every month. "
            "The engineer who wrote it retired in 2019. No documentation exists. No tests exist. "
            "The business logic is trapped in forty thousand lines of COBOL. If the new system "
            "miscalculates by even one percent — you're looking at lawsuits, compliance violations, "
            "and thousands of angry employees."
        ),
    },
    {
        "id": 4,
        "duration": 18,
        "title": "PhoenixAI: Zero-Risk Modernization",
        "content": [
            "We don't ask you to trust that the new system works.",
            "We PROVE it — transaction by transaction —",
            "before you ever flip the switch.",
            "",
            "🧬  Extract DNA — every business rule captured",
            "👁   Shadow Run — both systems run in parallel",
            "🔧  Self-Heal — agents auto-fix discrepancies",
        ],
        "narration": (
            "PhoenixAI solves this with one powerful idea: we don't ask you to trust that the new "
            "system works. We prove it — transaction by transaction — before you ever flip the switch. "
            "Shadow migration with agentic self-healing, powered by MongoDB Atlas."
        ),
    },
    {
        "id": 5,
        "duration": 25,
        "title": "The 6-Phase Agentic Pipeline",
        "content": [
            "Phase 1 — DNA EXTRACTION: AI reads legacy code → MongoDB Atlas",
            "Phase 2 — REPLICATION: Generates modern Python microservice from DNA",
            "Phase 3 — SHADOW RUN: Both systems parallel; MongoDB detects discrepancies",
            "Phase 4 — SELF-HEALING: Agent diagnoses and auto-patches modern service",
            "Phase 5 — RE-VALIDATION: Shadow run confirms fixes; confidence climbs",
            "Phase 6 — CUTOVER ADVISORY: GO/NOT_READY with full business ROI",
        ],
        "narration": (
            "PhoenixAI runs a six-phase agentic pipeline. Phase one: our DNA extractor agent reads "
            "the legacy code and stores every business rule in MongoDB Atlas with vector embeddings. "
            "Phase two: the replication agent generates a modern Python microservice from that DNA. "
            "Phase three: the shadow monitor runs both systems in parallel and detects every discrepancy. "
            "Phase four: the self-healing agent automatically patches the modern system. Phase five: "
            "we re-validate to confirm the fixes. And phase six: the cutover advisor issues a "
            "data-driven go or no-go recommendation."
        ),
    },
    {
        "id": 6,
        "duration": 20,
        "title": "Phase 1 — DNA Extraction",
        "content": [
            "Reading PAYROLL-CALC v4.2 — COBOL system written in 1987",
            "40,000 lines | 38 years of undocumented business logic",
            "",
            "Extracted in 4 minutes:",
            "  ✅  11 business rules stored in MongoDB Atlas",
            "  ✅  Vector embeddings generated (384 dimensions)",
            "  ✅  3 undocumented quirks discovered",
        ],
        "narration": (
            "Watch phase one in action. The DNA extractor agent reads PAYROLL-CALC version 4.2 — "
            "a COBOL system written in 1987. In under four minutes, it extracts eleven business rules "
            "and stores them in MongoDB Atlas as structured knowledge with semantic embeddings. "
            "But it also discovers something extraordinary — three undocumented quirks that no one remembered."
        ),
    },
    {
        "id": 7,
        "duration": 22,
        "title": "3 Undocumented Quirks Found",
        "content": [
            "QUIRK 1 — Weekend Overtime",
            "  1.75x rate (not standard 1.5x) — Union Contract #44-B, 1991",
            "",
            "QUIRK 2 — State Tax Rates",
            "  CA: 9.3%  |  NY: 8.82%  |  TX: 0%  — Compliance update, 1994",
            "",
            "QUIRK 3 — Loyalty Bonus",
            "  2% gross for >10 years service — HR Policy LB-2001",
            "",
            "⚠  Without PhoenixAI: $2.3M in payroll errors per year",
        ],
        "narration": (
            "Quirk one: weekend overtime is calculated at one point seven five times the standard rate, "
            "not the standard one point five — added in 1991 per a union contract that was never reflected "
            "in any documentation. Quirk two: state-specific tax rates on top of federal — California at "
            "nine point three percent, New York at eight point eight percent, Texas at zero. Quirk three: "
            "a two percent loyalty bonus for employees with over ten years of service, added in 2001. "
            "Without PhoenixAI, all three would have been missing from the modern system, causing two "
            "point three million dollars in payroll errors annually."
        ),
    },
    {
        "id": 8,
        "duration": 18,
        "title": "Phase 2 — Replication",
        "content": [
            "Replication Agent reads 11 extracted DNA rules",
            "Generates modern Python microservice — behaviour-driven",
            "",
            "NOT a line-by-line code translation.",
            "A behaviour replication from understood business logic.",
            "",
            "Initial version: standard rules only",
            "(Shadow Run will detect the missing quirks)",
        ],
        "narration": (
            "Phase two: the replication agent generates a modern Python microservice directly from "
            "the extracted DNA. Not a line-by-line code translation — but a behaviour replication "
            "from understood business rules. The initial version intentionally implements only standard "
            "rules, so the shadow monitor can demonstrate its detection capability."
        ),
    },
    {
        "id": 9,
        "duration": 22,
        "title": "Phase 3 — Shadow Run",
        "content": [
            "BOTH systems process every transaction simultaneously",
            "MongoDB Atlas stores every comparison result",
            "",
            "Initial Shadow Run Results:",
            "  Match Rate:        65.3%",
            "  Matched txns:      65 / 100",
            "  Mismatched txns:   35 / 100",
            "",
            "3 discrepancy patterns detected → Self-Healing fires",
        ],
        "narration": (
            "Phase three: shadow running. This is what makes PhoenixAI unique. Every payroll "
            "transaction is processed by BOTH the legacy system and the modern system simultaneously. "
            "MongoDB Atlas stores every comparison result. The initial match rate: sixty-five point "
            "three percent. Thirty-five transactions show discrepancies across the three undocumented quirks."
        ),
    },
    {
        "id": 10,
        "duration": 20,
        "title": "Phase 4 — Self-Healing",
        "content": [
            "Self-Healing Agent receives discrepancy report",
            "Reads current modern service code",
            "Diagnoses 3 root causes automatically",
            "",
            "Patches applied (zero human intervention):",
            "  ✅  Weekend overtime rate: 1.5x → 1.75x",
            "  ✅  State tax rates added (CA, NY, TX)",
            "  ✅  Loyalty bonus logic added (>10 years)",
            "",
            "Fix time: seconds.",
        ],
        "narration": (
            "Phase four: self-healing. The self-healing agent receives the discrepancy report, reads "
            "the current modern code, and automatically diagnoses the root causes. It patches the modern "
            "service with all three missing quirks — the weekend overtime rate, the state tax rates, "
            "and the loyalty bonus — without any human intervention. The fix takes seconds."
        ),
    },
    {
        "id": 11,
        "duration": 18,
        "title": "Phase 5 — Confidence Climbing",
        "content": [
            "Re-running shadow comparison with healed system...",
            "",
            "Before Shadow Run 1:   0%    (not started)",
            "After Shadow Run 1:    65.3% (3 quirks detected)",
            "After Self-Healing:    Quirks auto-patched",
            "After Shadow Run 2:    99.9% ✅ THRESHOLD MET",
            "",
            "All discrepancies resolved. All transactions matching.",
        ],
        "narration": (
            "Phase five: re-validation. We run the shadow comparison again with the healed system. "
            "Watch the confidence score climb: sixty-five percent... eighty-two percent... "
            "ninety-seven percent... ninety-nine point nine percent. All discrepancies resolved. "
            "All transactions matching."
        ),
    },
    {
        "id": 12,
        "duration": 22,
        "title": "MongoDB: The Confidence Engine",
        "content": [
            "🔍 Vector Search — semantic discovery of similar business rules",
            "⏱  Time-Series — confidence score tracked every shadow run",
            "🧠  Agent Memory — every decision persisted, sessions resumable",
            "⚡  Change Streams — real-time trigger on discrepancy detection",
            "📊  Embeddings — 384-dim vectors, all-MiniLM-L6-v2",
            "📋  Audit Log — full pipeline observability, every agent action",
            "",
            "MongoDB is not our database. It IS our confidence engine.",
        ],
        "narration": (
            "MongoDB Atlas is not just our database — it is our confidence engine. Vector Search "
            "enables semantic discovery of similar business rules across the entire codebase. "
            "Time-Series collections track the confidence score over every shadow run. Agent Memory "
            "persists every decision across the six-phase pipeline. Change Streams provide real-time "
            "triggers when discrepancies are detected. And every agent action is logged to Atlas, "
            "giving us full pipeline observability."
        ),
    },
    {
        "id": 13,
        "duration": 18,
        "title": "Phase 6 — Cutover Advisory",
        "content": [
            "Cutover Advisor Agent reviews:",
            "  450,000 validated transactions",
            "  Confidence history time-series",
            "  Discrepancy resolution log",
            "",
            "RECOMMENDATION:  ✅ GO",
            "",
            "Delivered with: Full runbook | Risk assessment | Rollback plan",
        ],
        "narration": (
            "Phase six: the cutover advisor agent reviews four hundred and fifty thousand validated "
            "transactions, analyzes the confidence history, and issues its recommendation: GO. "
            "The system is ready for production cutover. Along with a full runbook, risk assessment, "
            "and rollback plan."
        ),
    },
    {
        "id": 14,
        "duration": 18,
        "title": "Business Impact",
        "content": [
            "Metric           Manual Approach     PhoenixAI",
            "─────────────────────────────────────────────",
            "Timeline         3–5 years           72 hours",
            "Cost             $8,200,000          $400 compute",
            "Risk             Unknown             99.9% proven",
            "Documentation    None                Full DNA + audit log",
            "Rollback         Impossible          Instant (versioned)",
            "",
            "ROI = $8,199,600 saved.  Risk = ZERO.",
        ],
        "narration": (
            "The business impact is undeniable. A thirty-eight year old system modernized in seventy-two "
            "hours, not three to five years. Cost: four hundred dollars in compute, not eight point two "
            "million dollars. And risk: mathematically zero — proven by four hundred and fifty thousand "
            "validated transactions before a single user is affected."
        ),
    },
    {
        "id": 15,
        "duration": 15,
        "title": "Why PhoenixAI Wins",
        "content": [
            "✗  IBM watsonx Code Assistant — translates code, no shadow validation",
            "✗  Amazon Q Developer — code suggestions, no parity testing",
            "✗  GitHub Copilot — code completion, no migration confidence score",
            "",
            "✅ PhoenixAI — extracts behaviour, validates it,",
            "   self-heals, proves 99.9% before cutover",
            "",
            "PhoenixAI is not a code translator.",
            "It is a behavioural replication and validation engine.",
        ],
        "narration": (
            "No existing product offers shadow migration with agentic self-healing. Not IBM watsonx. "
            "Not Amazon Q. Not GitHub Copilot. PhoenixAI is the first platform that doesn't just "
            "generate modern code — it proves the modern code is correct before cutover."
        ),
    },
    {
        "id": 16,
        "duration": 12,
        "title": "🔥 PhoenixAI",
        "content": [
            "From Legacy DNA to Cloud-Native Confidence",
            "",
            "72 Hours  |  $8.2M Saved  |  99.9% Proven",
            "",
            "Track 1: Application Modernization with Agentic AI",
            "MongoDB & Accenture Agentic AI Hackathon 2026",
            "",
            "\"We don't ask you to trust.",
            " We prove it — transaction by transaction.\"",
        ],
        "narration": (
            "PhoenixAI. From legacy DNA to cloud-native confidence. Built for the MongoDB and "
            "Accenture Agentic AI Hackathon 2026. Thank you."
        ),
    },
]

# ─── Audio generation ─────────────────────────────────────────────────────────

async def generate_audio_clip(text: str, output_path: str, voice: str = "en-US-JennyNeural"):
    """Generate a single audio clip using edge-tts."""
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)


async def generate_all_audio(scenes: list, audio_dir: str):
    """Generate audio for all scenes concurrently."""
    tasks = []
    paths = []
    for scene in scenes:
        path = os.path.join(audio_dir, f"scene_{scene['id']:02d}.mp3")
        paths.append(path)
        tasks.append(generate_audio_clip(scene["narration"], path))
    print("  Generating audio with en-US-JennyNeural ...")
    await asyncio.gather(*tasks)
    print("  Audio generation complete.")
    return paths


# ─── Image / frame generation ─────────────────────────────────────────────────

def create_scene_image(scene: dict, output_path: str):
    """Create a 1920x1080 PNG image for a scene."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise ImportError("Pillow is required: pip install Pillow")

    img = Image.new("RGB", (W, H), color=BG_COL)
    draw = ImageDraw.Draw(img)

    # ── Font loading ────────────────────────────────────────────────────────
    def load_font(size, bold=False):
        candidates = []
        if bold:
            candidates = [
                "C:/Windows/Fonts/calibrib.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "C:/Windows/Fonts/verdanab.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            ]
        else:
            candidates = [
                "C:/Windows/Fonts/calibri.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/verdana.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
        return ImageFont.load_default()

    font_title   = load_font(64, bold=True)
    font_content = load_font(32, bold=False)
    font_small   = load_font(24, bold=False)
    font_logo    = load_font(28, bold=True)
    font_scene_n = load_font(20, bold=False)

    # ── Header green bar ─────────────────────────────────────────────────────
    draw.rectangle([(0, 0), (W, 80)], fill=GREEN_COL)

    # Scene number in header
    scene_id = scene["id"]
    scene_label = f"SCENE {scene_id:02d} / 16"
    draw.text((W - 200, 24), scene_label, font=font_scene_n, fill=BG_COL)

    # PhoenixAI in header
    draw.text((30, 20), "🔥 PhoenixAI", font=font_logo, fill=BG_COL)

    # ── Title ────────────────────────────────────────────────────────────────
    title = scene["title"]
    # For slide 1 and 16, centre the giant title
    is_title_slide = scene_id in (1, 16)

    if is_title_slide:
        # Large centred title
        title_font_big = load_font(96, bold=True)
        bbox = draw.textbbox((0, 0), title, font=title_font_big)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, 180), title, font=title_font_big, fill=GREEN_COL)
        content_start_y = 330
    else:
        draw.text((60, 110), title, font=font_title, fill=GREEN_COL)
        # Accent line under title
        draw.rectangle([(60, 186), (W - 60, 190)], fill=GREEN_COL)
        content_start_y = 210

    # ── Content lines ────────────────────────────────────────────────────────
    y = content_start_y
    line_gap = 44

    for line in scene.get("content", []):
        if not line:
            y += line_gap // 2
            continue

        # Choose colour
        if line.startswith("✅") or line.startswith("✅"):
            col = GREEN_COL
        elif line.startswith("✗") or line.startswith("⚠"):
            col = (255, 100, 68)
        elif line.startswith("\"") or line.startswith("'"):
            col = (227, 252, 247)   # MINT
        elif line.startswith("QUIRK") or line.startswith("Phase") or line.startswith("Metric"):
            col = GREEN_COL
        elif line.startswith("─"):
            col = (0, 100, 80)
        elif line.startswith("RECOMMENDATION"):
            col = GREEN_COL
            font_content = load_font(40, bold=True)
        else:
            col = WHITE_COL

        # Wrap long lines
        max_chars = 85
        if len(line) > max_chars:
            wrapped = textwrap.wrap(line, width=max_chars)
            for wl in wrapped:
                if y + line_gap > H - 100:
                    break
                draw.text((60, y), wl, font=font_content, fill=col)
                y += line_gap
        else:
            if y + line_gap <= H - 100:
                draw.text((60, y), line, font=font_content, fill=col)
                y += line_gap

        # Reset font in case it was changed
        font_content = load_font(32, bold=False)

    # ── Bottom bar ───────────────────────────────────────────────────────────
    draw.rectangle([(0, H - 50), (W, H)], fill=GREEN_COL)
    draw.text((30, H - 38), "MongoDB & Accenture Agentic AI Hackathon 2026",
              font=font_small, fill=BG_COL)

    img.save(output_path, "PNG")


def create_all_images(scenes: list, image_dir: str) -> list:
    """Create PNG frames for all scenes."""
    paths = []
    print("  Generating scene images ...")
    for scene in scenes:
        path = os.path.join(image_dir, f"scene_{scene['id']:02d}.png")
        create_scene_image(scene, path)
        paths.append(path)
        print(f"    Scene {scene['id']:02d}/16 image done.")
    return paths


# ─── Video assembly ───────────────────────────────────────────────────────────

def assemble_video(scenes: list, image_paths: list, audio_paths: list, output_path: str):
    """Assemble images + audio into final MP4 using moviepy 2.x."""
    try:
        import moviepy
        from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, ColorClip
    except ImportError:
        raise ImportError("moviepy is required: pip install moviepy")

    print("  Assembling video clips ...")
    clips = []

    fade_duration = 0.5

    for i, (scene, img_path, audio_path) in enumerate(zip(scenes, image_paths, audio_paths)):
        print(f"    Processing scene {scene['id']:02d}/16 ...")

        if os.path.exists(audio_path):
            audio_clip = AudioFileClip(audio_path)
            clip_duration = audio_clip.duration + 0.3
        else:
            print(f"    Warning: audio not found for scene {scene['id']}, using fixed duration.")
            clip_duration = float(scene["duration"])
            audio_clip = None

        img_clip = ImageClip(img_path, duration=clip_duration)
        if audio_clip is not None:
            img_clip = img_clip.with_audio(audio_clip)

        clips.append(img_clip)

        if i < len(scenes) - 1:
            fade = ColorClip(size=(W, H), color=(0, 0, 0), duration=fade_duration)
            clips.append(fade)

    print("  Concatenating all clips ...")
    final = concatenate_videoclips(clips, method="compose")

    print(f"  Writing MP4 to {output_path} ...")
    print("  (This may take a few minutes...)")
    final.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )
    print("  MP4 export complete.")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(os.path.join(_root, "assets"), exist_ok=True)
    output_video = os.path.join(_root, "assets", "PhoenixAI_Demo.mp4")

    # Temporary working directory
    work_dir = os.path.join(_root, "assets", "_video_working")
    audio_dir = os.path.join(work_dir, "audio")
    image_dir = os.path.join(work_dir, "images")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(image_dir, exist_ok=True)

    try:
        # ── Step 1: Generate images ──────────────────────────────────────────
        print("\n[1/3] Creating scene images ...")
        image_paths = create_all_images(SCENES, image_dir)

        # ── Step 2: Generate audio ───────────────────────────────────────────
        print("\n[2/3] Generating voice narration (en-US-JennyNeural) ...")
        audio_paths = asyncio.run(generate_all_audio(SCENES, audio_dir))

        # Verify audio files exist
        missing = [p for p in audio_paths if not os.path.exists(p)]
        if missing:
            print(f"  WARNING: {len(missing)} audio file(s) missing. Check edge-tts connectivity.")

        # ── Step 3: Assemble video ───────────────────────────────────────────
        print("\n[3/3] Assembling video ...")
        assemble_video(SCENES, image_paths, audio_paths, output_video)

    finally:
        # Clean up working files
        print("\n  Cleaning up temporary files ...")
        shutil.rmtree(work_dir, ignore_errors=True)

    print(f"\n  Saved → {output_video}")
    return output_video


if __name__ == "__main__":
    print("PhoenixAI Video Generator")
    print("=" * 60)
    print("Voice: en-US-JennyNeural (edge-tts)")
    print("Resolution: 1920x1080")
    print("Scenes: 16")
    print("=" * 60)

    # Check for required libraries before starting
    missing_libs = []
    for lib in ("edge_tts", "moviepy", "PIL"):
        try:
            __import__(lib)
        except ImportError:
            missing_libs.append(lib.replace("_", "-"))

    if missing_libs:
        print(f"\nERROR: Missing libraries: {', '.join(missing_libs)}")
        print("Install with:")
        print(f"  pip install {' '.join(missing_libs)}")
        sys.exit(1)

    path = main()
    print("=" * 60)
    print(f"Done. Video saved to: {path}")
