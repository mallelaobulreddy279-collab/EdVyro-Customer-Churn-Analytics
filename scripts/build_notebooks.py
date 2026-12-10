"""Converts the '# %%' percent-format scripts into executed .ipynb notebooks (stdout + last-expression outputs captured)."""
import ast, io, json, contextlib, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def parse(src):
    cells, cur, kind = [], [], None
    for line in src.splitlines():
        m = re.match(r"# %%( \[markdown\])?\s*$", line)
        if m:
            if kind: cells.append((kind, "\n".join(cur).strip("\n")))
            kind, cur = ("markdown" if m.group(1) else "code"), []
        else: cur.append(line)
    if kind: cells.append((kind, "\n".join(cur).strip("\n")))
    out = []
    for k, s in cells:
        if k == "markdown": s = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in s.splitlines())
        out.append((k, s))
    return out

def build(script, nb_path, image_notes):
    cells = parse(Path(script).read_text())
    os.chdir(Path(nb_path).parent); ns = {"__name__": "__main__"}; nb_cells = []; count = 0
    for kind, src in cells:
        lines = src.splitlines(keepends=True)
        if kind == "markdown":
            nb_cells.append({"cell_type": "markdown", "metadata": {}, "source": lines}); continue
        count += 1; outputs = []; buf = io.StringIO(); result = None
        tree = ast.parse(src)
        with contextlib.redirect_stdout(buf):
            body = tree.body
            if body and isinstance(body[-1], ast.Expr):
                exec(compile(ast.Module(body[:-1], []), "cell", "exec"), ns)
                result = eval(compile(ast.Expression(body[-1].value), "cell", "eval"), ns)
            else: exec(compile(tree, "cell", "exec"), ns)
        if buf.getvalue(): outputs.append({"output_type": "stream", "name": "stdout", "text": buf.getvalue().splitlines(keepends=True)})
        if result is not None: outputs.append({"output_type": "execute_result", "execution_count": count, "metadata": {}, "data": {"text/plain": repr(result).splitlines(keepends=True)}})
        nb_cells.append({"cell_type": "code", "metadata": {}, "execution_count": count, "outputs": outputs, "source": lines})
        for trigger, md in image_notes:
            if trigger in src: nb_cells.append({"cell_type": "markdown", "metadata": {}, "source": md.splitlines(keepends=True)})
    nb = {"cells": nb_cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    Path(nb_path).write_text(json.dumps(nb, indent=1))
    print("wrote", nb_path)

t2, t4 = ROOT / "02_Data_Quality_and_EDA", ROOT / "04_Segmentation_and_Risk_Model"
build(t2 / "02_data_quality_and_eda.py", t2 / "02_data_quality_and_eda.ipynb", [("# 9. Charts", ""), ("07_tenure_vs_tickets", "\n".join(f"![{n}](charts/{n})" for n in ["01_distributions.png", "02_boxplots_by_churn.png", "03_churn_by_contract.png", "04_churn_by_tenure_band.png", "05_churn_by_payment_method.png", "06_churn_by_subscription.png", "07_tenure_vs_tickets.png"]))])
build(t4 / "04_segmentation_and_risk_score.py", t4 / "04_segmentation_and_risk_score.ipynb", [("02_risk_scores.png", "![segments](charts/01_segments.png)\n\n![risk scores](charts/02_risk_scores.png)")])
