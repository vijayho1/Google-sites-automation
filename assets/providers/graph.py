"""
Google Sites Automation - Mathematical Graph Provider
=====================================================
Renders function and parametric math plots using NumPy and Matplotlib.
"""

from pathlib import Path
from typing import Dict, Any, List, Union
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from assets.providers.base import AssetProvider


class GraphProvider(AssetProvider):
    @property
    def name(self) -> str:
        return "GraphProvider (NumPy + Matplotlib)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.GRAPH

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec = request.spec
        expressions = spec.get("expression") or spec.get("expressions", ["x"])
        if isinstance(expressions, str):
            expressions = [expressions]

        x_range = spec.get("x_range", [-10, 10])
        num_points = spec.get("points", 500)
        title = spec.get("title", request.purpose or f"Graph: {', '.join(expressions)}")

        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{request.id}.png"

        try:
            x = np.linspace(float(x_range[0]), float(x_range[1]), int(num_points))

            # Safe math evaluation scope
            safe_scope = {
                "x": x,
                "np": np,
                "sin": np.sin,
                "cos": np.cos,
                "tan": np.tan,
                "exp": np.exp,
                "log": np.log,
                "sqrt": np.sqrt,
                "pi": np.pi,
                "e": np.e,
                "abs": np.abs,
            }

            fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
            ax.set_facecolor("#fafafa")
            fig.patch.set_facecolor("#ffffff")

            colors = ["#2563eb", "#dc2626", "#16a34a", "#9333ea", "#ea580c"]

            for idx, expr_str in enumerate(expressions):
                color = colors[idx % len(colors)]
                try:
                    # Clean expression syntax
                    clean_expr = expr_str.replace("^", "**")
                    if "=" in clean_expr:
                        clean_expr = clean_expr.split("=")[-1].strip()
                    y = eval(clean_expr, {"__builtins__": {}}, safe_scope)
                    ax.plot(x, y, label=f"y = {clean_expr}", color=color, linewidth=2)
                except Exception as eval_err:
                    plt.close(fig)
                    return AssetResult(
                        id=request.id,
                        status=AssetStatus.FAILED,
                        error=f"Error evaluating math expression '{expr_str}': {eval_err}",
                    )

            ax.axhline(0, color="#94a3b8", linewidth=0.8, linestyle="--")
            ax.axvline(0, color="#94a3b8", linewidth=0.8, linestyle="--")
            ax.grid(True, linestyle=":", alpha=0.6, color="#cbd5e1")
            ax.set_xlabel("x", fontsize=11, fontweight="bold", color="#334155")
            ax.set_ylabel("f(x)", fontsize=11, fontweight="bold", color="#334155")
            ax.set_title(title, fontsize=13, fontweight="bold", color="#0f172a", pad=12)

            if len(expressions) > 1 or spec.get("show_legend", True):
                ax.legend(loc="best", framealpha=0.9)

            fig.tight_layout()
            fig.savefig(out_path, format="png")
            plt.close(fig)

            return AssetResult(
                id=request.id,
                status=AssetStatus.RESOLVED,
                path=str(out_path.resolve()),
                metadata={
                    "expressions": expressions,
                    "x_range": x_range,
                    "title": title,
                },
            )

        except Exception as e:
            plt.close("all")
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Graph generation error: {str(e)}",
            )
