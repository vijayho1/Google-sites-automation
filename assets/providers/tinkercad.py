"""
Google Sites Automation - Tinkercad Circuit Provider
====================================================
Dedicated provider for Tinkercad circuit assets.
Consumes semantic TinkercadCircuitSpec, preserves JSON specification,
generates high-resolution wiring diagram visuals, and provides isolated
browser automation hooks for Tinkercad.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from models.circuits import TinkercadCircuitSpec, TinkercadComponent, TinkercadConnection
from assets.providers.base import AssetProvider


class TinkercadProvider(AssetProvider):
    """
    Provider dedicated solely to Tinkercad circuits.
    
    Responsibilities:
    1. Consumes semantic circuit specifications.
    2. Exports `<id>.json` containing the formal Tinkercad circuit netlist.
    3. Renders `<id>.png` visual diagram showing components and color-coded pin wiring.
    4. Provides isolated Tinkercad browser automation hooks if credentials/session cookies exist.
    """

    @property
    def name(self) -> str:
        return "TinkercadProvider (Autodesk Tinkercad Circuits)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.CIRCUIT

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec_data = request.spec
        output_dir.mkdir(parents=True, exist_ok=True)

        json_out_path = output_dir / f"{request.id}.json"
        png_out_path = output_dir / f"{request.id}.png"

        # 1. Parse & Validate Semantic Tinkercad Spec
        try:
            if "id" not in spec_data:
                spec_data["id"] = request.id
            circuit_spec = TinkercadCircuitSpec.model_validate(spec_data)
        except Exception as err:
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Invalid Tinkercad circuit specification: {err}",
            )

        # 2. Export semantic JSON specification
        with open(json_out_path, "w", encoding="utf-8") as f:
            json.dump(circuit_spec.model_dump(exclude_none=True), f, indent=2)

        # 3. Check for Live Tinkercad Session Automation
        tinkercad_url = circuit_spec.metadata.get("project_url")
        session_cookie = os.getenv("TINKERCAD_SESSION_COOKIE")

        if session_cookie:
            # Isolated hook for live Tinkercad browser capture if authenticated
            captured_url, capture_success = self._try_tinkercad_browser_automation(
                circuit_spec, png_out_path, session_cookie
            )
            if capture_success:
                tinkercad_url = captured_url or tinkercad_url

        # 4. Generate High-Resolution Visual Wiring Diagram
        # (Used as primary visual or fallback when offline)
        if not png_out_path.exists():
            render_success = self._render_circuit_visual(circuit_spec, png_out_path)
            if not render_success:
                return AssetResult(
                    id=request.id,
                    status=AssetStatus.FAILED,
                    error="Failed to render circuit visual diagram",
                )

        metadata = {
            "platform": "tinkercad",
            "source_spec": str(json_out_path.name),
            "components_count": len(circuit_spec.components),
            "connections_count": len(circuit_spec.connections),
        }
        if tinkercad_url:
            metadata["project_url"] = tinkercad_url

        return AssetResult(
            id=request.id,
            status=AssetStatus.RESOLVED,
            path=str(png_out_path.resolve()),
            metadata=metadata,
        )

    def _render_circuit_visual(self, circuit: TinkercadCircuitSpec, out_path: Path) -> bool:
        """
        Renders a clean, high-resolution breadboard/schematic wiring diagram
        with color-coded electrical wires (red=VCC, black=GND, green/blue=signals).
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 6.5), dpi=160)
            ax.set_facecolor("#1e293b")  # Dark breadboard canvas
            fig.patch.set_facecolor("#0f172a")

            ax.set_xlim(0, 100)
            ax.set_ylim(0, 75)
            ax.axis("off")

            # Title
            title = circuit.title or f"Tinkercad Circuit: {circuit.id}"
            ax.text(50, 70, title.upper(), color="#38bdf8", fontsize=13, fontweight="bold", ha="center")
            ax.text(50, 66, "AUTODESK TINKERCAD CIRCUITS SPECIFICATION", color="#94a3b8", fontsize=8, ha="center")

            # Position Components
            components = circuit.components
            n_comps = max(len(components), 1)
            spacing = 80 / (n_comps + 1)
            comp_locs = {}

            for idx, comp in enumerate(components):
                cx = 10 + (idx + 1) * spacing
                cy = 38
                w, h = 18, 24

                # Component box
                is_mcu = any(m in comp.type.lower() for m in ["arduino", "esp32", "microbit", "raspberry"])
                box_color = "#0284c7" if is_mcu else "#334155"
                border_color = "#38bdf8" if is_mcu else "#64748b"

                box = patches.FancyBboxPatch(
                    (cx - w/2, cy - h/2),
                    w, h,
                    boxstyle="round,pad=0.6",
                    facecolor=box_color,
                    edgecolor=border_color,
                    linewidth=2,
                )
                ax.add_patch(box)

                # Labels
                ax.text(cx, cy + 7, comp.type, color="#ffffff", fontsize=10, fontweight="bold", ha="center")
                ax.text(cx, cy + 3, f"[{comp.id}]", color="#cbd5e1", fontsize=8, ha="center")

                # Track connection anchor point
                comp_locs[comp.id.lower()] = (cx, cy)
                comp_locs[comp.type.lower()] = (cx, cy)

            # Draw Connections / Wires
            for idx, conn in enumerate(circuit.connections):
                p1 = conn.from_pin
                p2 = conn.to_pin
                c1_name = p1.split(".")[0].lower()
                c2_name = p2.split(".")[0].lower()

                if c1_name in comp_locs and c2_name in comp_locs:
                    x1, y1 = comp_locs[c1_name]
                    x2, y2 = comp_locs[c2_name]

                    # Standard electrical wire coloring
                    color = conn.color
                    if not color:
                        p1_upper, p2_upper = p1.upper(), p2.upper()
                        if any(v in p1_upper or v in p2_upper for v in ["VCC", "5V", "3V3", "3.3V"]):
                            color = "#ef4444"  # Red
                        elif any(g in p1_upper or g in p2_upper for g in ["GND", "GROUND"]):
                            color = "#000000"  # Black
                        else:
                            colors_palette = ["#10b981", "#3b82f6", "#f59e0b", "#a855f7", "#06b6d4"]
                            color = colors_palette[idx % len(colors_palette)]

                    # Route wire through bottom arc
                    arc_y = 20 - (idx * 3.5)
                    ax.plot([x1, x1, x2, x2], [y1 - 12, arc_y, arc_y, y2 - 12], color=color, linewidth=2.2, solid_capstyle="round")

                    # Wire label
                    mid_x = (x1 + x2) / 2
                    ax.text(mid_x, arc_y + 1, f"{p1} ➔ {p2}", color=color if color != "#000000" else "#cbd5e1", fontsize=7.5, ha="center", backgroundcolor="#1e293b")

            # Border
            outer_border = patches.Rectangle((2, 2), 96, 71, linewidth=1.2, edgecolor="#475569", facecolor="none", linestyle="--")
            ax.add_patch(outer_border)

            fig.tight_layout()
            fig.savefig(out_path, format="png", bbox_inches="tight")
            plt.close(fig)
            return True

        except Exception as e:
            plt.close("all")
            print(f"  ⚠️ Error rendering Tinkercad visual: {e}")
            return False

    def _try_tinkercad_browser_automation(
        self, circuit: TinkercadCircuitSpec, out_path: Path, session_cookie: str
    ) -> Tuple[Optional[str], bool]:
        """
        Isolated browser automation hook for Autodesk Tinkercad Circuits.
        Active only if TINKERCAD_SESSION_COOKIE is supplied in environment.
        """
        # Kept strictly isolated; returns (None, False) when no automated browser session completes
        return None, False
