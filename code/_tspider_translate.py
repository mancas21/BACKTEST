#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_tspider_translate.py -- build the reviewed cell registry for the
TrendSpider-100 campaign.

Reads code/tspider100_specs/specs.json (source of record) + matrix.json
(triage), and for every PORTABLE / PORTABLE_DECL row:

  * extracts the entry DSL text, the exit DSL text (if any) and the exit
    table rows;
  * resolves the declared side (short books are named Short in the title);
  * attaches the declared-reconstruction specials (turtle, orb3r);
  * runs the engine's parser over the entry/exit text -- ANY unparsed leaf
    raises here, before any market run (the s101 pre-flight lesson);
  * emits code/tspider100_specs/cells.json (the reviewed registry the
    adapter runs from) and REVIEW.md (side-by-side raw text vs parsed
    tree, for the human review pass).

NOT_PORTABLE / NO_DATA / NO_DATA_FOREIGN rows carry class + reason only.
"""
import json
import os
import pathlib
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

SPEC_DIR = os.path.join(HERE, "tspider100_specs")

SPECIALS = {
    "68bf4f-turtle-trader-long-daily-both-systems": {
        "kind": "turtle", "atr_mult": 2.0},
    "6977b3-orb-trading-strategy-backtest-3r-long": {
        "kind": "orb3r", "direction": 1},
    "6977b4-orb-trading-strategy-backtest-3r-short": {
        "kind": "orb3r", "direction": -1},
}
SESSION_EXIT = {
    "6977b3-orb-trading-strategy-backtest-3r-long",
    "6977b4-orb-trading-strategy-backtest-3r-short",
}


def render_tree(node, depth=0):
    pad = "  " * depth
    if hasattr(node, "op"):
        lines = [f"{pad}{node.op.upper()} of the following"]
        for ch in node.children:
            lines += render_tree(ch, depth + 1)
        return lines
    kinds = {"cross": "CROSS", "cmp_ent": "CMP ent", "cmp_const": "CMP const",
             "px_const": "PX const", "px_vs_ent": "PX vs ent",
             "pattern": "PATTERN", "month": "MONTH", "candletime": "CANDLETIME",
             "within_range": "WITHIN-RANGE", "by_at_least": "BY-AT-LEAST",
             "incr": "INCR", "price_verb": "PRICE-VERB"}
    label = kinds.get(node.kind, node.kind)
    args = {}
    for k, v in node.args.items():
        if isinstance(v, dict):
            args[k] = (f"{v.get('name')}({v.get('params')})"
                       f"[{v.get('sub')}]off={v.get('off')}")
        else:
            args[k] = v
    return [f"{pad}{label}: {args}"]


def main():
    import tspider_engine as E

    specs = json.load(open(os.path.join(SPEC_DIR, "specs.json"),
                           encoding="utf-8"))
    matrix = json.load(open(os.path.join(SPEC_DIR, "matrix.json"),
                            encoding="utf-8"))
    by_slug = {s["slug"]: s for s in specs if s["slug"] != "page"}
    cells = {}
    review = []
    n_ok = 0
    for row in matrix:
        slug = row["slug"]
        base = {"slug": slug, "title": row.get("title"),
                "symbol": row["symbol"], "tf": row["tf"],
                "class": row["class"], "price": row.get("price")}
        if not row["class"].startswith("PORTABLE"):
            base["reason"] = ("custom TrendSpider indicator, internals not "
                              "published" if row["class"] == "NOT_PORTABLE"
                              else "no data source in this repo")
            cells[slug] = base
            continue
        spec = by_slug[slug]
        entry_text = exit_text = None
        for cb in spec.get("condition_blocks", []):
            if cb["section"].startswith("Entry"):
                entry_text = cb["text"]
            elif cb["section"].startswith("Exit"):
                exit_text = cb["text"]
        if entry_text is None:
            raise ValueError("no entry text for %s" % slug)
        title = spec.get("title") or ""
        # "Long/Short" titles trade the LONG leg here (the store entry is
        # the long side; the short use is a separate symbol declared)
        tl_ = title.lower()
        side = -1 if ("short" in tl_ and "long/short" not in tl_) else 1
        cell = dict(base)
        cell.update({
            "entry_text": entry_text,
            "exit_text": exit_text,
            "exits": rows_guard(spec.get("exits", [])),
            "side": side,
            "special": SPECIALS.get(slug),
            "session_exit": slug in SESSION_EXIT,
        })
        if slug in SPECIALS:
            tree_in = tree_out = None
            review.append("(special: DSL kept as source of record only)")
        else:
            tree_in = E.parse_block(entry_text)
            tree_out = E.parse_block(exit_text) if exit_text else None
        ex = E.parse_exits(cell["exits"]) if cell["exits"] else []
        cell["exit_kinds"] = sorted({e["kind"] for e in ex})
        cells[slug] = cell
        n_ok += 1
        review.append("\n" + "=" * 90)
        review.append(f"SLUG {slug}  symbol={row['symbol']} tf={row['tf']} "
                      f"side={'SHORT' if side == -1 else 'long'} "
                      f"special={cell['special']}")
        review.append(f"RAW ENTRY:\n{entry_text}")
        review.append("PARSED ENTRY:")
        if tree_in is not None:
            review.extend(render_tree(tree_in))
        if exit_text:
            review.append(f"RAW EXIT:\n{exit_text}")
            review.append("PARSED EXIT:")
            if tree_out is not None:
                review.extend(render_tree(tree_out))
        if cell["exits"]:
            review.append("EXIT TABLE -> %r" % ex)

    out = os.path.join(SPEC_DIR, "cells.json")
    pathlib.Path(out).write_text(json.dumps(cells, indent=1),
                                 encoding="utf-8")
    pathlib.Path(os.path.join(SPEC_DIR, "REVIEW.md")).write_text(
        "\n".join(review) + "\n", encoding="utf-8")
    print(f"translated {n_ok} portable cells; "
          f"{len(cells) - n_ok} declared unportable/no-data -> cells.json")


def rows_guard(rows):
    return rows if rows else []


if __name__ == "__main__":
    main()
