"""
Google Sites Automation - AI Content Analyzer (Stage A)
======================================================
Analyzes user prompts and source materials (PDF, Markdown, text files)
to produce a structured ContentUnderstanding object.
Extracts mathematical formulas for graphs, tabular data for charts,
and hardware component/wiring specs for Tinkercad circuits.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple
from pydantic import BaseModel, Field

from models.circuits import TinkercadCircuitSpec, TinkercadComponent, TinkercadConnection


class ContentUnderstanding(BaseModel):
    """
    Structured comprehension of user intent and source materials.
    Passed to the SitePlanner (Stage B) to generate the final site definition.
    """
    purpose: str = Field(description="Core objective or theme of the website")
    audience: str = Field(default="General / Professional", description="Intended target audience")
    topics: List[str] = Field(default_factory=list, description="Primary topics or chapters to cover")
    entities: List[str] = Field(default_factory=list, description="Named entities (people, companies, products, courses)")
    key_facts: List[str] = Field(default_factory=list, description="Important factual bullets or takeaways")
    suggested_pages: List[str] = Field(default_factory=list, description="Recommended page navigation hierarchy")
    recommended_theme: str = Field(default="vision", description="Suggested Google Sites theme")

    # Special Asset Plans
    planned_graphs: List[Dict[str, Any]] = Field(default_factory=list, description="Mathematical function graph specs")
    planned_charts: List[Dict[str, Any]] = Field(default_factory=list, description="Data/metric chart specs")
    planned_circuits: List[TinkercadCircuitSpec] = Field(default_factory=list, description="Structured Tinkercad circuit specs")
    circuit_warnings: List[str] = Field(default_factory=list, description="Warnings if circuit info is incomplete")


def extract_source_text(source: Union[str, Path]) -> str:
    """Extract text from a file path (PDF, Markdown, TXT) or return raw string."""
    path_obj = Path(source) if isinstance(source, (str, Path)) else None
    if path_obj and path_obj.exists() and path_obj.is_file():
        suffix = path_obj.suffix.lower()
        if suffix == ".pdf":
            try:
                import pypdf
                reader = pypdf.PdfReader(str(path_obj))
                text_parts = [page.extract_text() or "" for page in reader.pages]
                return "\n".join(text_parts)
            except Exception as e:
                return f"[Error reading PDF {path_obj.name}: {e}]"
        else:
            try:
                return path_obj.read_text(encoding="utf-8")
            except Exception:
                return path_obj.read_text(encoding="latin-1", errors="ignore")
    return str(source)


class ContentAnalyzer:
    """
    Processes user prompts and input source materials into a ContentUnderstanding model.
    """

    def analyze(self, prompt: str, sources: Optional[List[Union[str, Path]]] = None) -> ContentUnderstanding:
        sources = sources or []
        extracted_source_texts = [extract_source_text(s) for s in sources]
        combined_text = f"{prompt}\n" + "\n".join(extracted_source_texts)

        lower_text = combined_text.lower()
        purpose = prompt.strip() if prompt else "Project Showcase Portal"

        # 1. Determine Audience, Theme, and Pages
        if "portfolio" in lower_text or "resume" in lower_text:
            audience = "Recruiters, Engineers, Clients"
            suggested_pages = ["Projects", "Experience", "Contact"]
            recommended_theme = "vision"
        elif "course" in lower_text or "math" in lower_text or "education" in lower_text or "algebra" in lower_text:
            audience = "Students, Educators, Researchers"
            suggested_pages = ["Syllabus", "Chapters", "Assignments"]
            recommended_theme = "simple"
        elif any(w in lower_text for w in ["circuit", "electronics", "hardware", "arduino", "tinkercad", "sensor", "iot"]):
            audience = "Hardware Engineers, Students, Makers"
            suggested_pages = ["Schematics", "Firmware", "Benchmarks"]
            recommended_theme = "level"
        else:
            audience = "General Audience"
            suggested_pages = ["Overview", "Details", "Contact"]
            recommended_theme = "vision"

        # 2. Extract Mathematical Graphs (e.g. y = sin(x), y = x^2)
        planned_graphs = self._extract_graphs(combined_text)

        # 3. Extract Data Charts (e.g. 2023 -> 10, Revenue -> Year)
        planned_charts = self._extract_charts(combined_text)

        # 4. Extract Tinkercad Circuits
        planned_circuits, circuit_warnings = self._extract_circuits(combined_text)

        return ContentUnderstanding(
            purpose=purpose,
            audience=audience,
            suggested_pages=suggested_pages,
            recommended_theme=recommended_theme,
            planned_graphs=planned_graphs,
            planned_charts=planned_charts,
            planned_circuits=planned_circuits,
            circuit_warnings=circuit_warnings,
        )

    def _extract_graphs(self, text: str) -> List[Dict[str, Any]]:
        graphs = []
        # Find matches for y = <expr> or f(x) = <expr>
        raw_matches = re.findall(r"(?:y|f\(x\))\s*=\s*([^,\n\r;\.]+)", text, re.IGNORECASE)

        valid_exprs = []
        for raw in raw_matches:
            # Split if joined by 'and' or 'or'
            parts = re.split(r"\b(?:and|or|with|where)\b", raw, flags=re.IGNORECASE)
            for p in parts:
                p_clean = re.sub(r"^(?:y|f\(x\))\s*=\s*", "", p.strip(), flags=re.IGNORECASE).strip()
                # Keep only valid math characters
                if any(sym in p_clean for sym in ["x", "sin", "cos", "tan", "exp"]) and not any(w in p_clean.lower() for w in ["website", "create", "project"]):
                    valid_exprs.append(p_clean)

        for idx, expr_clean in enumerate(valid_exprs):
            graphs.append({
                "id": f"math_graph_{idx+1}",
                "expression": expr_clean,
                "x_range": [-3.14159, 3.14159] if any(t in expr_clean for t in ["sin", "cos", "tan"]) else [-5, 5],
                "title": f"Function Plot: y = {expr_clean}",
            })

        # Fallback detection for explicit prompts if no regex matched
        if not graphs and ("sine" in text.lower() or "sin(x)" in text.lower()):
            graphs.append({
                "id": "math_graph_sine",
                "expression": "sin(x)",
                "x_range": [-3.14159, 3.14159],
                "title": "Sine Wave Oscillation",
            })
        if not graphs and ("parabola" in text.lower() or "x^2" in text.lower()):
            graphs.append({
                "id": "math_graph_parabola",
                "expression": "x**2",
                "x_range": [-5, 5],
                "title": "Quadratic Function: y = x^2",
            })
        return graphs

    def _extract_charts(self, text: str) -> List[Dict[str, Any]]:
        charts = []
        # Pattern: 2023 -> 10 or 2023: 10 or Year 2023 = 10
        datapoints = re.findall(r"(\b\d{4}\b|\bQ[1-4]\b|[A-Za-z]+)\s*(?:->|:|=>|=)\s*(\d+(?:\.\d+)?)", text)
        if len(datapoints) >= 2:
            labels = [p[0] for p in datapoints]
            values = [float(p[1]) for p in datapoints]
            charts.append({
                "id": "data_metrics_chart",
                "chart_type": "bar",
                "title": "System Performance & Metrics",
                "labels": labels,
                "data": values,
                "x_label": "Timeline / Category",
                "y_label": "Value",
            })
        return charts

    def _extract_circuits(self, text: str) -> Tuple[List[TinkercadCircuitSpec], List[str]]:
        circuits: List[TinkercadCircuitSpec] = []
        warnings: List[str] = []

        # Known hardware components
        comp_patterns = [
            (r"\b(Arduino(?:\s+Uno(?:\s+R3)?)?)\b", "Arduino Uno R3"),
            (r"\b(ESP32(?:\s+NodeMCU)?)\b", "ESP32"),
            (r"\b(DHT11|DHT22)\b", "DHT11 Sensor"),
            (r"\b(Soil\s+Moisture(?:\s+Sensor)?)\b", "Soil Moisture Sensor"),
            (r"\b(OLED(?:\s+Display)?|SSD1306)\b", "OLED Display"),
            (r"\b(MQ-?\d+|Gas\s+Sensor)\b", "MQ Gas Sensor"),
            (r"\b(LED|Light\s+Emitting\s+Diode)\b", "LED"),
            (r"\b(Resistor(?:\s*\d+k?)?)\b", "Resistor"),
            (r"\b(Servo(?:\s+Motor)?|SG90)\b", "Servo Motor"),
        ]

        found_components: List[TinkercadComponent] = []
        seen_types = set()

        for pattern, std_name in comp_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches and std_name not in seen_types:
                seen_types.add(std_name)
                comp_id = std_name.lower().replace(" ", "_").split()[0]
                found_components.append(TinkercadComponent(id=comp_id, type=std_name))

        if not found_components:
            return circuits, warnings

        # Extract Pin Connections (e.g. sensor.VCC -> arduino.5V)
        conn_matches = re.findall(
            r"\b([A-Za-z0-9_]+\.[A-Za-z0-9_]+|[A-Za-z0-9_]+)\s*(?:->|=>|\bto\b|\bconnected to\b)\s*([A-Za-z0-9_]+\.[A-Za-z0-9_]+|[A-Za-z0-9_]+)\b",
            text,
            re.IGNORECASE
        )

        pin_keywords = {"vcc", "gnd", "5v", "3v3", "3.3v", "data", "sig", "out", "in", "sda", "scl", "rx", "tx", "vin", "a0", "a1", "a2", "a3", "a4", "a5", "d0", "d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "d9", "d10", "d11", "d12", "d13"}
        connections: List[TinkercadConnection] = []
        for c1, c2 in conn_matches:
            c1_s, c2_s = c1.strip(), c2.strip()
            # Must either have a dot (e.g. DHT11.VCC) or be a recognized pin/bus name
            has_dot = "." in c1_s or "." in c2_s
            is_pin = c1_s.lower() in pin_keywords or c2_s.lower() in pin_keywords
            if has_dot or is_pin:
                connections.append(TinkercadConnection(from_pin=c1_s, to_pin=c2_s))

        # Check for safety: If components exist but wiring is not specified
        if found_components and not connections:
            warnings.append(
                f"Source mentions hardware components ({', '.join([c.type for c in found_components])}) "
                "but does not specify pin-to-pin wiring connections. Default safe wiring plan applied."
            )
            # Add safe canonical wiring if Arduino + DHT11 or common pair
            has_mcu = any("arduino" in c.type.lower() or "esp32" in c.type.lower() for c in found_components)
            mcu_id = next((c.id for c in found_components if "arduino" in c.type.lower() or "esp32" in c.type.lower()), "mcu")
            for c in found_components:
                if c.id != mcu_id:
                    connections.append(TinkercadConnection(from_pin=f"{c.id}.VCC", to_pin=f"{mcu_id}.5V", color="red"))
                    connections.append(TinkercadConnection(from_pin=f"{c.id}.GND", to_pin=f"{mcu_id}.GND", color="black"))
                    connections.append(TinkercadConnection(from_pin=f"{c.id}.DATA", to_pin=f"{mcu_id}.D2", color="green"))

        circuits.append(
            TinkercadCircuitSpec(
                id="electronics_circuit",
                title="Tinkercad Circuit Schematic",
                description="Circuit interface extracted from project documentation",
                components=found_components,
                connections=connections,
            )
        )

        return circuits, warnings
