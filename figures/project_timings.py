"""The timing tables of the digitopo card of projects.html, from the JSON
files of figures/timings/ (one per machine, written by benches/timings.py
of the digitopo repository). Writes the tables between the two
"digitopo timings" comments of projects.html.

    python figures/project_timings.py

The first table gives the times on the machine of figures/timings/ whose
file name comes first; the second, the speed-up of digitopo over pink26 on
every machine (only when there are several machines).
"""

import html
import json
from pathlib import Path

HERE = Path(__file__).parent
PAGE = HERE.parent / "projects.html"
BEGIN = "<!-- digitopo timings: begin (written by figures/project_timings.py) -->"
END = "<!-- digitopo timings: end -->"
INDENT = "            "


def seconds(t):
    if t < 0.01:
        return f"{t * 1000:.2f} ms"
    if t < 0.1:
        return f"{t * 1000:.1f} ms"
    if t < 1:
        return f"{t * 1000:.0f} ms"
    if t < 10:
        return f"{t:.2f} s"
    return f"{t:.1f} s"


def function_name(name):
    """distance_map (squared Euclidean): the name as code, the rest as text."""
    code, _, rest = name.partition(" (")
    return f"<code>{html.escape(code)}</code>" + (f" ({html.escape(rest)}" if rest else "")


def grouped(rows):
    """The indices of the rows, grouped by image, in the order of first appearance."""
    groups = {}
    for i, row in enumerate(rows):
        groups.setdefault(row["image"], []).append(i)
    return groups.items()


def ratio(pink26, digitopo):
    r = pink26 / digitopo
    text = f"×{r:.2g}" if r < 10 else f"×{r:.0f}"
    return f'<td class="ratio{" slower" if r < 1 else ""}">{text}</td>'


def machine_name(m, cores=True):
    name = f"{m['cpu']}, {m['os']}"
    return f"{name}, {m['cores']} cores" if cores else name


def times_table(timings):
    m = timings["machine"]
    rows = []
    for image, indices in grouped(timings["rows"]):
        rows.append(f'<tr class="group"><th colspan="5" scope="rowgroup">{html.escape(image)}</th></tr>')
        for i in indices:
            row = timings["rows"][i]
            rows.append(
                f'<tr><th scope="row">{function_name(row["function"])}</th>'
                f'<td>{seconds(row["pink26"])}</td>'
                f'<td>{seconds(row["digitopo_1_thread"])}</td>'
                f'<td>{seconds(row["digitopo"])}</td>'
                f'{ratio(row["pink26"], row["digitopo"])}</tr>'
            )
    return (
        f'<table class="timings">\n'
        f'<caption>{html.escape(m["label"])}: {html.escape(machine_name(m))}</caption>\n'
        f'<thead><tr><th scope="col">Function</th><th scope="col">pink26 (C)</th>'
        f'<th scope="col">digitopo, 1 thread</th><th scope="col">digitopo, {m["cores"]} cores</th>'
        f'<th scope="col">Speed-up</th></tr></thead>\n'
        f'<tbody>\n' + "\n".join(rows) + "\n</tbody>\n</table>"
    )


def ratios_table(machines):
    head = "".join(
        f'<th scope="col">{html.escape(m["machine"]["label"])}'
        f'<span>{html.escape(machine_name(m["machine"]))}</span></th>'
        for m in machines
    )
    rows = []
    for image, indices in grouped(machines[0]["rows"]):
        rows.append(f'<tr class="group"><th colspan="{len(machines) + 1}" scope="rowgroup">'
                    f'{html.escape(image)}</th></tr>')
        for i in indices:
            cells = "".join(ratio(m["rows"][i]["pink26"], m["rows"][i]["digitopo"]) for m in machines)
            rows.append(f'<tr><th scope="row">{function_name(machines[0]["rows"][i]["function"])}</th>'
                        f'{cells}</tr>')
    return (
        '<table class="timings">\n'
        '<caption>Speed-up of digitopo (all cores) over pink26, by machine</caption>\n'
        f'<thead><tr><th scope="col">Function</th>{head}</tr></thead>\n'
        '<tbody>\n' + "\n".join(rows) + "\n</tbody>\n</table>"
    )


def main():
    files = sorted((HERE / "timings").glob("*.json"))
    machines = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    for m in machines:
        assert all(row["same"] for row in m["rows"]), m["machine"]["label"]
        assert [(r["function"], r["image"]) for r in m["rows"]] == \
               [(r["function"], r["image"]) for r in machines[0]["rows"]], "different cases"
    tables = [times_table(machines[0])]
    if len(machines) > 1:
        tables.append(ratios_table(machines))
    ref = machines[0]["machine"]
    note = (
        f'<p class="note">Best of 5 runs (3 above one second), pink26 {ref["pink26"]} and '
        f'digitopo {ref["digitopo"]} from their releases, Python {ref["python"]}. '
        "Images of random blobs; the two libraries give the same result in every case. "
        "Speed-up: time of pink26 over time of digitopo on all the cores. "
        'Script: <a href="https://github.com/alainlebret/digitopo/blob/main/benches/timings.py">'
        "benches/timings.py</a>.</p>"
    )
    block = (
        '<div class="timings-block">\n<h4>Computation times</h4>\n'
        + "\n".join(f'<div class="table-scroll">\n{t}\n</div>' for t in tables)
        + "\n" + note + "\n</div>"
    )
    block = "\n".join(INDENT + line for line in block.split("\n"))
    page = PAGE.read_text(encoding="utf-8")
    start = page.index(BEGIN) + len(BEGIN)
    stop = page.index(END)
    page = page[:start] + "\n" + block + "\n" + INDENT + page[stop:]
    PAGE.write_text(page, encoding="utf-8")
    print(f"{len(machines)} machine(s): " + ", ".join(m["machine"]["label"] for m in machines))


if __name__ == "__main__":
    main()
