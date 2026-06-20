#!/usr/bin/env python3
"""T1.2 — LaTeX ablation-table parser.

Consumes LaTeX source (a `.tex` string, or the `.tex` members of an arXiv `.eprint`
tarball) and returns structured tables, flagging which are ablation studies and which
row is the full/complete configuration. Stdlib only.

Scope (plan T1.2 + risk register): targets well-formed `tabular` tables from
conference papers. Higher-is-better metrics assumed for the implicit full-model
fallback (documented limitation; explicit "Full"/"Ours" labels are preferred).

Design contract for downstream stages:
  - Table.is_ablation          -> only ablation tables become records (T1.3)
  - Table.full_row()           -> member_positive half of every pair (G1)
  - Table.data_rows (others)   -> member_negative halves
  - Table.cell_numbers()       -> the set every generated numeric MUST belong to (T1.3 guard)
"""
from __future__ import annotations

import gzip
import io
import re
import tarfile
from dataclasses import dataclass, field
from pathlib import Path

# --- cue vocabularies ---------------------------------------------------------
ABLATION_CUE = re.compile(r"\bablat", re.I)                       # ablation, ablations
FULL_CUE = re.compile(r"\b(full|ours|complete|default|proposed|all components|w/?\s*all)\b", re.I)
DROP_PREFIX = re.compile(r"^(?:w/?o\.?|without|no|drop(?:ping)?|remove|removing|minus|[-–−])\s*", re.I)
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")

_FORMAT_CMDS = ("textbf", "textit", "emph", "texttt", "mathbf", "mathrm",
                "text", "bm", "underline", "textsc", "color", "boldmath")
_RULE_CMDS = re.compile(r"\\(?:hline|toprule|midrule|bottomrule|cmidrule(?:\[[^\]]*\])?(?:\([^)]*\))?(?:\{[^}]*\})?)")
_BARE_CMDS = re.compile(r"\\(?:bf|it|rm|sc|tiny|small|large|centering|raggedright|arraybackslash)\b")


@dataclass
class Row:
    label: str                       # first cell (configuration name)
    cells: list[str]
    numbers: dict[int, float]        # column index -> parsed number
    is_full_model: bool = False
    raw: str = ""


@dataclass
class Table:
    caption: str | None
    label: str | None
    columns: list[str]
    rows: list[Row]
    is_ablation: bool = False
    metric_cols: list[int] = field(default_factory=list)

    def full_row(self) -> Row | None:
        for r in self.rows:
            if r.is_full_model:
                return r
        return None

    def data_rows(self) -> list[Row]:
        """Ablation rows = every non-full data row."""
        return [r for r in self.rows if not r.is_full_model]

    def primary_metric_col(self) -> int | None:
        return self.metric_cols[0] if self.metric_cols else None

    def cell_numbers(self) -> set[float]:
        out: set[float] = set()
        for r in self.rows:
            out.update(r.numbers.values())
        return out


# --- cell / text cleaning -----------------------------------------------------
def clean_cell(s: str) -> str:
    """Strip LaTeX formatting to plain text. Pragmatic, not a full parser."""
    s = s.strip()
    s = re.sub(r"(?<!\\)%.*$", "", s)
    s = re.sub(r"\\multicolumn\{[^{}]*\}\{[^{}]*\}\{(.*?)\}", r"\1", s)
    s = re.sub(r"\\multirow\{[^{}]*\}\{[^{}]*\}\{(.*?)\}", r"\1", s)
    for _ in range(3):  # unwrap nested formatting commands
        s = re.sub(r"\\(?:%s)\{(.*?)\}" % "|".join(_FORMAT_CMDS), r"\1", s)
    s = re.sub(r"\\(?:cite|citep|citet|ref|label|footnote)\{[^{}]*\}", "", s)
    s = s.replace("$", "")
    s = s.replace(r"\%", "%").replace(r"\&", "&").replace("~", " ").replace(r"\,", "").replace(r"\;", "")
    s = _BARE_CMDS.sub("", s)
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)   # drop any remaining \command (arrows, \dots, ...)
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def cell_number(s: str) -> float | None:
    m = NUM_RE.search(s)
    return float(m.group()) if m else None


def ablated_component(row_label: str) -> str:
    comp = DROP_PREFIX.sub("", row_label).strip()
    return comp or row_label


# --- structural parsing -------------------------------------------------------
def _balanced(text: str, brace_start: int) -> tuple[str | None, int]:
    depth = 0
    for i in range(brace_start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[brace_start + 1:i], i
    return None, brace_start


def _extract_cmd_arg(block: str, cmd: str) -> str | None:
    m = re.search(r"\\%s\*?\s*(?:\[[^\]]*\])?\s*\{" % cmd, block)
    if not m:
        return None
    content, _ = _balanced(block, m.end() - 1)
    return content


def _split_rows(body: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for chunk in re.split(r"\\\\", body):
        chunk = _RULE_CMDS.sub(" ", chunk)
        chunk = re.sub(r"%.*", "", chunk)
        if not chunk.strip():
            continue
        protected = chunk.replace(r"\&", "\x00")
        cells = [clean_cell(c.replace("\x00", r"\&")) for c in protected.split("&")]
        if all(c == "" for c in cells):
            continue
        rows.append(cells)
    return rows


def _build_table(caption: str | None, label: str | None, tabular_body: str) -> Table | None:
    raw_rows = _split_rows(tabular_body)
    if len(raw_rows) < 2:
        return None

    # header = first row with <2 numeric cells; otherwise synthesize names
    header_idx = 0
    for i, cells in enumerate(raw_rows):
        if sum(cell_number(c) is not None for c in cells) < 2:
            header_idx = i
            break
    columns = raw_rows[header_idx]
    data = raw_rows[header_idx + 1:]
    if not data:
        return None

    rows: list[Row] = []
    for cells in data:
        numbers = {i: cell_number(c) for i, c in enumerate(cells)}
        numbers = {i: v for i, v in numbers.items() if v is not None}
        rows.append(Row(label=cells[0] if cells else "", cells=cells, numbers=numbers,
                        raw=" & ".join(cells)))

    ncols = max((len(r.cells) for r in rows), default=0)
    metric_cols = [c for c in range(1, ncols)
                   if sum(1 for r in rows if c in r.numbers) >= max(1, len(rows) // 2)]

    is_abl = bool(caption and ABLATION_CUE.search(caption))
    table = Table(caption=caption, label=label, columns=columns, rows=rows,
                  is_ablation=is_abl, metric_cols=metric_cols)
    _mark_full_model(table)
    return table


def _mark_full_model(table: Table) -> None:
    # 1) explicit label cue
    for r in table.rows:
        if FULL_CUE.search(r.label):
            r.is_full_model = True
            return
    # 2) fallback: best value in the primary metric column (higher-is-better assumption)
    pc = table.primary_metric_col()
    if pc is None:
        return
    scored = [r for r in table.rows if pc in r.numbers]
    if scored:
        max(scored, key=lambda r: r.numbers[pc]).is_full_model = True


def parse_latex(text: str) -> list[Table]:
    """Parse all tables in a LaTeX source string."""
    tables: list[Table] = []
    # table floats (carry caption/label)
    consumed_spans: list[tuple[int, int]] = []
    for m in re.finditer(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", text, re.DOTALL):
        block = m.group(1)
        consumed_spans.append(m.span())
        caption = _extract_cmd_arg(block, "caption")
        caption = clean_cell(caption) if caption else None
        label = _extract_cmd_arg(block, "label")
        tm = re.search(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", block, re.DOTALL)
        if tm:
            t = _build_table(caption, label, tm.group(1))
            if t:
                tables.append(t)
    # bare tabulars outside any table float (no caption)
    for m in re.finditer(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", text, re.DOTALL):
        if any(a <= m.start() <= b for a, b in consumed_spans):
            continue
        t = _build_table(None, None, m.group(1))
        if t:
            tables.append(t)
    return tables


# --- corpus loading (arXiv .eprint = gzipped tar of sources) -------------------
def iter_tex_from_eprint(path: Path) -> list[str]:
    """Return the text of every .tex file inside an arXiv .eprint blob.

    e-print blobs are usually gzipped tarballs; sometimes a single gzipped .tex;
    occasionally plain text. Tolerant of all three.
    """
    blob = path.read_bytes()
    # try tar (optionally gz)
    try:
        with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
            out = []
            for member in tar.getmembers():
                if member.isfile() and member.name.endswith(".tex"):
                    f = tar.extractfile(member)
                    if f:
                        out.append(f.read().decode("utf-8", "replace"))
            if out:
                return out
    except (tarfile.TarError, OSError):
        pass
    # try single gzip
    try:
        return [gzip.decompress(blob).decode("utf-8", "replace")]
    except OSError:
        pass
    return [blob.decode("utf-8", "replace")]


def parse_eprint(path: Path) -> list[Table]:
    tables: list[Table] = []
    for tex in iter_tex_from_eprint(path):
        tables.extend(parse_latex(tex))
    return tables


if __name__ == "__main__":  # debug aid: python parse_tables.py some.tex
    import sys
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    for i, t in enumerate(parse_latex(src)):
        full = t.full_row()
        print(f"[{i}] ablation={t.is_ablation} cols={t.columns} "
              f"full={full.label if full else None} rows={len(t.rows)} nums={sorted(t.cell_numbers())}")
