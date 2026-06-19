"""
Reference: Excalidraw element builders for Python.

Use these helpers to generate Excalidraw schemas programmatically.
Each element MUST include versionNonce, isDeleted, and seed.
"""

import json
import random

_vnonce = 1000


def rect(id_, x, y, w, h, color, roundness=2):
    """Create an Excalidraw rectangle with bound text element."""
    global _vnonce
    _vnonce += 1
    return {
        "type": "rectangle", "version": 1,
        "versionNonce": _vnonce, "isDeleted": False,
        "id": id_,
        "fillStyle": "solid", "strokeWidth": 2,
        "strokeStyle": "solid", "roughness": 0,
        "opacity": 100, "angle": 0,
        "x": x, "y": y, "width": w, "height": h,
        "seed": random.randint(1, 999999),
        "strokeColor": "#36454f",
        "backgroundColor": color,
        "roundness": {"type": roundness},
        "boundElements": [{"id": f"t_{id_}", "type": "text"}],
    }


def text(id_, x, y, w, h, txt, size=13, color="#1a1a1a",
         container=None, align="center"):
    """Create an Excalidraw text element. Set container=rect_id inside a rect."""
    global _vnonce
    _vnonce += 1
    el = {
        "type": "text", "version": 1,
        "versionNonce": _vnonce, "isDeleted": False,
        "id": id_,
        "fillStyle": "solid", "strokeWidth": 0,
        "strokeStyle": "solid", "roughness": 0,
        "opacity": 100, "angle": 0,
        "x": x, "y": y, "width": w, "height": h,
        "seed": random.randint(1, 999999),
        "strokeColor": color,
        "backgroundColor": "transparent",
        "text": txt, "fontSize": size, "fontFamily": 1,
        "textAlign": align, "verticalAlign": "middle",
    }
    if container:
        el["containerId"] = container
    return el


def arrow(id_, x1, y1, x2, y2, color="#94a3b8", width=2, style="solid"):
    """Create an Excalidraw arrow from (x1,y1) to (x2,y2)."""
    global _vnonce
    _vnonce += 1
    return {
        "type": "arrow", "version": 1,
        "versionNonce": _vnonce, "isDeleted": False,
        "id": id_,
        "fillStyle": "solid", "strokeWidth": width,
        "strokeStyle": style, "roughness": 1,
        "opacity": 100, "angle": 0,
        "x": x1, "y": y1,
        "width": x2 - x1, "height": y2 - y1,
        "seed": random.randint(1, 999999),
        "strokeColor": color,
        "backgroundColor": "transparent",
        "points": [[0, 0], [x2 - x1, y2 - y1]],
    }


def label(x, y, txt, size=13, color="#475569"):
    """Create a section label text."""
    global _vnonce
    _vnonce += 1
    return text(f"lbl_{_vnonce}", x, y, 500, 20, txt,
                size=size, color=color, align="left")


def build_schema(elements, background="#f8f9fa"):
    """Wrap elements into a complete Excalidraw schema dict."""
    return {
        "elements": elements,
        "appState": {"viewBackgroundColor": background},
    }


# ── Example: full CRM schema ──

def example_crm_schema():
    """Generate a full CRM schema with lifecycle, roles, finance, docs, materials."""
    els = []
    H, GAP, W = 54, 22, 108
    X0 = 55

    # Title
    els.append(text("ttl", X0, 8, 600, 32,
                    "🏗️ CRM — Полная схема", size=22, color="#1e293b", align="left"))

    # Lifecycle row 1
    y = 88
    stages_r1 = [
        ("📥 Лид", "#dbeafe"), ("📞 Контакт", "#bfdbfe"),
        ("🚗 Выезд", "#fef3c7"), ("📐 Замер", "#fde68a"),
        ("🧮 Предрасчёт", "#fed7aa"), ("📋 КП", "#fca5a5"),
    ]
    for i, (name, color) in enumerate(stages_r1):
        x = X0 + i * (W + GAP)
        rid = f"r1_{i}"
        els.append(rect(rid, x, y, W, H, color))
        els.append(text(f"t_{rid}", x + 4, y + H // 2 - 10, W - 8, 20,
                        name, 9, container=rid))
        if i > 0:
            els.append(arrow(f"a1_{i}", x - GAP, y + H // 2, x, y + H // 2))

    return build_schema(els)


if __name__ == "__main__":
    schema = example_crm_schema()
    print(f"Generated {len(schema['elements'])} elements")
    with open("/tmp/schema-example.json", "w") as f:
        json.dump(schema, f, ensure_ascii=False)
    print("Saved to /tmp/schema-example.json")
