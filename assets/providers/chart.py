"""
Google Sites Automation - Chart Asset Provider
==============================================
Renders statistical charts (line, bar, pie, scatter) using Matplotlib.
"""

from pathlib import Path
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from assets.providers.base import AssetProvider


class ChartProvider(AssetProvider):
    @property
    def name(self) -> str:
        return "ChartProvider (Matplotlib)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.CHART

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec = request.spec
        chart_type = spec.get("chart_type", "bar").lower()
        title = spec.get("title", request.purpose or "Chart")
        data = spec.get("data", [])
        x_key = spec.get("x", "x")
        y_key = spec.get("y", "y")

        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{request.id}.png"

        try:
            fig, ax = plt.subplots(figsize=(8, 5), dpi=150)

            # Style styling
            ax.set_facecolor("#fafafa")
            fig.patch.set_facecolor("#ffffff")

            if chart_type == "line":
                if data and isinstance(data[0], dict):
                    x_vals = [d.get(x_key) for d in data]
                    y_vals = [d.get(y_key) for d in data]
                else:
                    x_vals = spec.get("x_values", list(range(len(data))))
                    y_vals = data

                ax.plot(x_vals, y_vals, marker="o", color="#2563eb", linewidth=2.5, markersize=6)
                ax.grid(True, linestyle="--", alpha=0.5, color="#cbd5e1")

            elif chart_type in ["bar", "column"]:
                if data and isinstance(data[0], dict):
                    x_vals = [str(d.get(x_key)) for d in data]
                    y_vals = [d.get(y_key) for d in data]
                else:
                    x_vals = [str(x) for x in spec.get("labels", range(len(data)))]
                    y_vals = data

                bars = ax.bar(x_vals, y_vals, color="#3b82f6", edgecolor="#1d4ed8", width=0.55)
                ax.grid(True, axis="y", linestyle="--", alpha=0.5, color="#cbd5e1")

            elif chart_type == "pie":
                if data and isinstance(data[0], dict):
                    labels = [str(d.get(x_key)) for d in data]
                    values = [d.get(y_key) for d in data]
                else:
                    labels = spec.get("labels", [f"Item {i+1}" for i in range(len(data))])
                    values = data

                colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899"]
                ax.pie(values, labels=labels, autopct="%1.1f%%", colors=colors[:len(values)], startangle=140)

            elif chart_type == "scatter":
                if data and isinstance(data[0], dict):
                    x_vals = [d.get(x_key) for d in data]
                    y_vals = [d.get(y_key) for d in data]
                else:
                    x_vals = spec.get("x_values", list(range(len(data))))
                    y_vals = data

                ax.scatter(x_vals, y_vals, color="#0ea5e9", s=60, edgecolors="#0284c7")
                ax.grid(True, linestyle="--", alpha=0.5, color="#cbd5e1")

            else:
                plt.close(fig)
                return AssetResult(
                    id=request.id,
                    status=AssetStatus.FAILED,
                    error=f"Unsupported chart_type: '{chart_type}'",
                )

            if chart_type != "pie":
                if spec.get("x_label"):
                    ax.set_xlabel(spec["x_label"], fontsize=11, fontweight="bold", color="#334155")
                if spec.get("y_label"):
                    ax.set_ylabel(spec["y_label"], fontsize=11, fontweight="bold", color="#334155")

            ax.set_title(title, fontsize=13, fontweight="bold", color="#0f172a", pad=12)
            fig.tight_layout()
            fig.savefig(out_path, format="png")
            plt.close(fig)

            return AssetResult(
                id=request.id,
                status=AssetStatus.RESOLVED,
                path=str(out_path.resolve()),
                metadata={
                    "chart_type": chart_type,
                    "title": title,
                    "dimensions": [8, 5],
                    "format": "png",
                },
            )

        except Exception as e:
            plt.close("all")
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Chart generation error: {str(e)}",
            )
