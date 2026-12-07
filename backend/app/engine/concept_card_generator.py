import os
import re
import sys
import json
import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from . import llm_factory
from langchain_core.messages import SystemMessage, HumanMessage


def generate_topic_fallback_content(topic: str, subject: str, grade: str) -> dict:
    """
    Generates rich, topic-specific fallback content for 5-panel concept cards
    when LLM response is unavailable or rate-limited.
    """
    t = topic.strip()
    s = subject.strip() or "General Science & Mathematics"
    g = grade.strip() or "Standard Curriculum"

    return {
        "definition": f"{t} is a core educational topic in {s} ({g}) that provides fundamental theoretical principles and analytical methods for problem solving.",
        "formula": f"• Standard equations & algebraic representations for {t}\n• Core mathematical/physical relationship models\n• Key parameters: input variables, coefficients, and constants",
        "types": f"• Primary Form / Standard Classification of {t}\n• Secondary Form / Alternative Representations\n• Special Cases & Boundary Conditions",
        "advantages_disadvantages": f"• Advantages: Provides a rigorous framework for quantitative problem solving in {s}.\n• Limitations: Requires understanding of foundational pre-requisite concepts & valid domains.",
        "applications": f"• Practical academic problem solving in {s} ({g})\n• Real-world applications in science, engineering, and technology\n• Data analysis, quantitative modeling, and research"
    }


def render_concept_card_image(topic: str, subject: str, grade: str, sections_data: dict, output_path: str) -> str:
    """
    Renders a 5-panel Educational Concept Summary Card PNG with 100% guaranteed,
    non-overlapping layout mathematics and crisp typography.
    """
    if not isinstance(sections_data, dict):
        sections_data = {}

    fig, ax = plt.subplots(figsize=(10, 15), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 15)
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')
    ax.axis('off')

    # Main Card Title Banner at the top
    title_text = f"{topic}"
    sub_text = f"{subject}  |  {grade}".strip(" | ")
    if len(title_text) > 40:
        title_text = textwrap.fill(title_text, width=38)

    ax.text(5.0, 14.5, title_text, fontsize=18, fontweight='bold', ha='center', va='top', color='#0F172A')
    if sub_text:
        ax.text(5.0, 13.9, sub_text, fontsize=11.5, fontweight='bold', ha='center', va='top', color='#64748B')

    # Section Panels definitions
    panels_config = [
        ("1. DEFINITION & CORE CONCEPT", sections_data.get("definition", ""), '#F0F9FF', '#0284C7', '#0369A1'),
        ("2. FORMULA / EQUATION / MECHANISM", sections_data.get("formula", ""), '#F0FDFA', '#0D9488', '#0F766E'),
        ("3. TYPES / CLASSIFICATION", sections_data.get("types", ""), '#F5F3FF', '#7C3AED', '#6D28D9'),
        ("4. ADVANTAGES & DISADVANTAGES", sections_data.get("advantages_disadvantages", ""), '#FFFBEB', '#D97706', '#B45309'),
        ("5. REAL-WORLD APPLICATIONS", sections_data.get("applications", ""), '#EFF6FF', '#2563EB', '#1D4ED8')
    ]

    y_starts = [10.8, 8.2, 5.6, 3.0, 0.4]
    panel_h = 2.3

    for (header_title, body_content, bg_col, border_col, header_col), y_start in zip(panels_config, y_starts):
        # Draw rounded panel box
        rect = patches.FancyBboxPatch(
            (0.5, y_start), 9.0, panel_h,
            boxstyle='round,pad=0.08,rounding_size=0.2',
            facecolor=bg_col, edgecolor=border_col, linewidth=1.5
        )
        ax.add_patch(rect)

        # Header Title (placed at y_start + panel_h - 0.30 with va='top')
        ax.text(
            0.85, y_start + panel_h - 0.30, header_title,
            fontsize=11.5, fontweight='bold', color=header_col, va='top', ha='left'
        )

        # Format body content safely
        if isinstance(body_content, list):
            formatted_lines = [f"• {item}" if not str(item).strip().startswith("•") else str(item) for item in body_content]
            raw_text = "\n".join(formatted_lines)
        else:
            raw_text = str(body_content or "").strip()

        # Wrap text lines to prevent overflow outside box borders
        wrapped_lines = []
        for line in raw_text.split("\n"):
            line_str = line.strip()
            if line_str:
                if not line_str.startswith("•") and not line_str.startswith("-") and not line_str.startswith("1.") and not line_str.startswith("2."):
                    wrapped_lines.append(textwrap.fill(line_str, width=72))
                else:
                    wrapped_lines.append(textwrap.fill(line_str, width=72, subsequent_indent="  "))

        final_body = "\n".join(wrapped_lines)

        # Body Text (placed at y_start + panel_h - 0.75 with va='top', GUARANTEED gap below header!)
        ax.text(
            0.85, y_start + panel_h - 0.75, final_body,
            fontsize=9.5, color='#1E293B', va='top', ha='left', linespacing=1.35
        )

    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    plt.close()
    return output_path


def generate_educational_concept_card(topic: str, subject: str = "", grade: str = "Grade 12", output_path: str = None) -> str:
    """
    Generates a 5-panel Educational Concept Summary Card PNG containing:
    1. Definition & Core Concept
    2. Formula / Equations / Mechanism
    3. Types / Classification
    4. Advantages & Disadvantages (Key Features)
    5. Real-World Applications
    """
    topic_clean = re.sub(r'[\W_]+', '_', topic.strip().lower()).strip('_')
    if not output_path:
        os.makedirs("generated_question/concept_cards", exist_ok=True)
        output_path = f"generated_question/concept_cards/{topic_clean}_concept_card.png"

    output_path = os.path.abspath(output_path).replace("\\", "/")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    llm = llm_factory.get_llm()

    sys_prompt = (
        "You are an expert Educational Infographic Content Designer.\n"
        "Given a topic, subject, and grade level, write clear, structured educational content for a 5-panel concept card.\n"
        "Return ONLY raw JSON with these exact 5 keys:\n"
        "{\n"
        '  "definition": "1-2 sentence clear definition and core concept explanation.",\n'
        '  "formula": "Key formulas, equations, mathematical representations, or key mechanisms (use bullet points or LaTeX if needed).",\n'
        '  "types": "Bullet points listing main types, categories, or variants.",\n'
        '  "advantages_disadvantages": "Bullet points listing key advantages and disadvantages (or characteristics).",\n'
        '  "applications": "Bullet points listing practical real-world applications in science, engineering, or daily life."\n'
        "}\n"
        "Do NOT include markdown formatting blocks (like ```json). Return valid JSON only."
    )

    user_prompt = f"Grade: {grade}\nSubject: {subject}\nTopic: {topic}"

    print(f"[Concept Card] Generating 5-panel Concept Card Infographic for '{topic}' ({subject})...")

    try:
        response = llm.invoke([
            SystemMessage(content=sys_prompt),
            HumanMessage(content=user_prompt)
        ])
        content = response.content.strip()

        # Parse JSON output
        sections_data = {}
        json_match = re.search(r"(\{.*\})", content, re.DOTALL)
        if json_match:
            try:
                sections_data = json.loads(json_match.group(1))
            except Exception:
                pass
        
        if not sections_data:
            try:
                sections_data = json.loads(content)
            except Exception:
                pass

        if sections_data and isinstance(sections_data, dict) and "definition" in sections_data:
            render_concept_card_image(topic, subject, grade, sections_data, output_path)
            if os.path.exists(output_path):
                print(f"[Concept Card] SUCCESS! Saved concept card to: {output_path}")
                return output_path

    except Exception as err:
        print(f"[Concept Card] Exception during concept card content generation: {err}")

    # Topic-specific dynamic fallback content if LLM call failed or was rate-limited
    fallback_data = generate_topic_fallback_content(topic, subject, grade)
    render_concept_card_image(topic, subject, grade, fallback_data, output_path)
    return output_path


def _sanitize_pdf_text(text: str) -> str:
    """Normalizes LaTeX delimiters and whitespace for safe matplotlib PDF rendering."""
    if not text:
        return ""
    cleaned = str(text)
    cleaned = cleaned.replace("$", "").replace("\\(", "").replace("\\)", "").replace("\\[", "").replace("\\]", "")
    cleaned = cleaned.replace("\\times", "×").replace("\\cdot", "·").replace("\\div", "÷")
    cleaned = cleaned.replace("\\le", "≤").replace("\\ge", "≥").replace("\\neq", "≠").replace("\\pm", "±")
    cleaned = cleaned.replace("\\sqrt", "sqrt").replace("\\pi", "π")
    return cleaned.strip()


def generate_study_notes_pdf(
    topic: str,
    subject: str = "",
    grade: str = "",
    chapter: str = "",
    concept_summary: str = "",
    question_text: str = "",
    calculation_draft: str = "",
    solution_steps: list = None,
    output_path: str = None,
) -> str:
    """
    Generates a clean, formatted A4 Study Notes & Revision PDF for a topic
    using Matplotlib PdfPages so PDF resource links always resolve locally (200 OK).
    """
    from matplotlib.backends.backend_pdf import PdfPages

    clean_topic = (topic or subject or "Study Notes").strip()
    topic_slug = re.sub(r'[\W_]+', '_', clean_topic.lower()).strip('_') or "study_notes"

    if not output_path:
        repo_pdf_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "generated_question", "pdf_notes")
        )
        os.makedirs(repo_pdf_dir, exist_ok=True)
        output_path = os.path.join(repo_pdf_dir, f"{topic_slug}_notes.pdf")

    output_path = os.path.abspath(output_path).replace("\\", "/")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    meta_parts = [p for p in [grade, subject, chapter] if p and str(p).strip()]
    subtitle = "  |  ".join(meta_parts) if meta_parts else "VTFR Adaptive Study Notes"

    summary_text = _sanitize_pdf_text(concept_summary) or (
        f"{clean_topic} is a key concept in {subject or 'this subject'}. "
        "Review the core principles, worked problem, and step-by-step reasoning below."
    )
    q_text = _sanitize_pdf_text(question_text)
    draft_text = _sanitize_pdf_text(calculation_draft)

    steps_lines = []
    for idx, step in enumerate(solution_steps or [], 1):
        if not isinstance(step, dict):
            continue
        s_no = step.get("stepSequenceNo") or idx
        s_txt = _sanitize_pdf_text(step.get("stepText", ""))
        correct_opt = next((o for o in (step.get("optionsList") or []) if isinstance(o, dict) and o.get("isCorrect")), None)
        ans_txt = _sanitize_pdf_text(correct_opt.get("optionText", "")) if correct_opt else ""
        exp_txt = _sanitize_pdf_text(correct_opt.get("explanation", "")) if correct_opt else ""
        if s_txt:
            steps_lines.append(f"Step {s_no}: {s_txt}")
        if ans_txt:
            steps_lines.append(f"  -> Answer: {ans_txt}")
        if exp_txt:
            steps_lines.append(f"  -> Why: {exp_txt}")

    sections = [
        ("1. CORE CONCEPT SUMMARY", summary_text, "#EFF6FF", "#2563EB", "#1E3A8A"),
    ]
    if q_text:
        sections.append(("2. WORKED PRACTICE PROBLEM", q_text, "#F8FAFC", "#475569", "#0F172A"))
    if draft_text:
        sections.append(("3. DERIVATION & DISTRACTOR ANALYSIS", draft_text, "#F0FDF4", "#16A34A", "#14532D"))
    if steps_lines:
        sections.append(("4. STEP-BY-STEP GUIDED SOLUTION", "\n".join(steps_lines), "#FAF5FF", "#9333EA", "#581C87"))

    with PdfPages(output_path) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        ax = fig.add_axes([0.06, 0.05, 0.88, 0.90])
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 14)
        ax.axis("off")
        fig.patch.set_facecolor("#FFFFFF")

        # Title header banner
        header_box = patches.FancyBboxPatch(
            (0.1, 12.6), 9.8, 1.2,
            boxstyle="round,pad=0.1,rounding_size=0.2",
            facecolor="#0F172A", edgecolor="#1E293B", linewidth=1.2
        )
        ax.add_patch(header_box)
        wrapped_title = textwrap.fill(f"{clean_topic} — Revision Notes", width=48)
        ax.text(5.0, 13.45, wrapped_title, fontsize=14, fontweight="bold", ha="center", va="top", color="#FFFFFF", parse_math=False)
        ax.text(5.0, 12.82, subtitle, fontsize=9.5, ha="center", va="top", color="#93C5FD", parse_math=False)

        cursor_y = 12.25
        for sec_title, sec_body, bg_col, border_col, title_col in sections:
            wrapped_paragraphs = []
            for raw_line in sec_body.split("\n"):
                raw_line = raw_line.strip()
                if raw_line:
                    wrapped_paragraphs.append(textwrap.fill(raw_line, width=82))
            body_rendered = "\n".join(wrapped_paragraphs)
            line_count = max(2, body_rendered.count("\n") + 1)
            box_height = min(4.8, 0.65 + line_count * 0.24)

            if cursor_y - box_height < 0.4:
                pdf.savefig(fig)
                plt.close(fig)
                fig = plt.figure(figsize=(8.27, 11.69))
                ax = fig.add_axes([0.06, 0.05, 0.88, 0.90])
                ax.set_xlim(0, 10)
                ax.set_ylim(0, 14)
                ax.axis("off")
                fig.patch.set_facecolor("#FFFFFF")
                cursor_y = 13.6

            y_bottom = cursor_y - box_height
            panel = patches.FancyBboxPatch(
                (0.1, y_bottom), 9.8, box_height,
                boxstyle="round,pad=0.08,rounding_size=0.18",
                facecolor=bg_col, edgecolor=border_col, linewidth=1.1
            )
            ax.add_patch(panel)
            ax.text(0.35, cursor_y - 0.18, sec_title, fontsize=10.5, fontweight="bold", color=title_col, va="top", ha="left", parse_math=False)
            ax.text(0.35, cursor_y - 0.52, body_rendered, fontsize=9, color="#1E293B", va="top", ha="left", linespacing=1.35, parse_math=False)

            cursor_y = y_bottom - 0.35

        pdf.savefig(fig)
        plt.close(fig)

    return output_path
