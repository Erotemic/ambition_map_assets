#!/usr/bin/env python3
"""Write `pieces.json`: the frame and the walks of each piece of Monroeville.

The art owns these numbers (`targets/props/monroeville_props.py` in the sprite
renderer). Run this after a change to a building, with the Python of the
sprite renderer:

    PYTHONPATH=tools/ambition_sprite2d_renderer <python> game/ambition_map_assets/ambition_content/generators/monroeville/export_pieces.py
"""
import json
from pathlib import Path

from ambition_sprite2d_renderer.targets.props.monroeville_props import PIECES, WALKS

rows = {name.removeprefix("monroeville_"): {"frame": list(piece.frame), "walks": [list(w) for w in WALKS.get(name, ())]} for name, piece in PIECES.items()}
text = "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in rows.items()) + "\n}\n"
(Path(__file__).parent / "pieces.json").write_text(text)
