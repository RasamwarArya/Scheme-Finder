"""Assemble the final report PDF."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, Spacer

from report_base import (BODY, CAPTION, GREEN, GREEN2, H1, H2, Report, build_toc,
                         OUT, P, figure)
from report_ch1_2 import cover, certificate, abstract, acknowledgement, chapter1, chapter2
from report_ch3_5 import chapter3, chapter4, chapter5
from report_ch6_8 import chapter6, chapter7, chapter8, references, appendices


def build():
    doc = Report(str(OUT))
    story = []

    # ── front matter ───────────────────────────────────────────────
    story += cover()
    story.append(PageBreak())
    story += certificate()
    story.append(PageBreak())
    story += abstract()
    story.append(PageBreak())
    story += acknowledgement()
    story.append(PageBreak())

    story.append(P("TABLE OF CONTENTS", H1))
    story.append(Spacer(1, 6 * mm))
    story.append(build_toc())
    story.append(PageBreak())

    # list of tables and figures
    story.append(P("LIST OF TABLES", H1))
    story.append(Spacer(1, 4 * mm))
    for t in [
        "Table 2.1: Comparative analysis of existing research and approaches",
        "Table 3.1: Limitations of the existing systems",
        "Table 3.2: Comparison between the existing systems and the proposed system",
        "Table 4.1: Hardware requirements",
        "Table 4.2: Software requirements and their role",
        "Table 5.1: Module responsibilities and their dependencies",
        "Table 5.2: Corpus record structure",
        "Table 5.3: Three-valued decision logic",
        "Table 6.1: Project directory structure",
        "Table 7.1: Rule-engine test groups and their outcomes",
        "Table 7.2: Functional test cases and results",
        "Table 7.3: Model benchmark results",
        "Table 7.4: Corpus statistics",
        "Table 7.5: The schemes in the verified corpus",
        "Table 7.6: Performance measurements on the development machine",
        "Table 7.7: Limitations and their mitigations",
    ]:
        story.append(P(t, CAPTION))
    story.append(Spacer(1, 5 * mm))
    story.append(P("LIST OF FIGURES", H1))
    story.append(Spacer(1, 4 * mm))
    for f in [
        "Figure 5.1: Logical architecture of the Scheme Finder",
        "Figure 5.2: End-to-end flow of the proposed methodology",
        "Figure 7.1: Assertions in the rule-engine test suite",
        "Figure 7.2: NVIDIA NIM model benchmark",
        "Figure 7.3: Composition of the verified corpus",
        "Figure 7.4: The public website",
        "Figure 7.5: Matching schemes with the reason for each decision",
        "Figure 7.6: The interface in Telugu",
        "Figure 7.7: The layout at 390 px",
    ]:
        story.append(P(f, CAPTION))
    story.append(PageBreak())

    # ── chapters ───────────────────────────────────────────────────
    story += chapter1()
    story.append(PageBreak())
    story += chapter2()
    story.append(PageBreak())
    story += chapter3()
    story.append(PageBreak())
    story += chapter4()
    story.append(PageBreak())
    story += chapter5()
    story.append(PageBreak())
    story += chapter6()
    story.append(PageBreak())
    story += chapter7()
    story.append(PageBreak())
    story += chapter8()
    story.append(PageBreak())
    story += references()
    story.append(PageBreak())
    story += appendices()

    doc.multiBuild(story)
    print(f"PDF written: {OUT}")
    print(f"size: {OUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    build()
