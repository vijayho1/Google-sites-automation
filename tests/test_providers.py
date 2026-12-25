"""
Tests for Asset Providers (Charts, Graphs, Code Snippets, Circuits, Diagrams, Web Images)
"""

import pytest
from pathlib import Path
from PIL import Image

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest
from assets.providers.chart import ChartProvider
from assets.providers.graph import GraphProvider
from assets.providers.code import CodeSnippetProvider
from assets.providers.circuit import CircuitProvider
from assets.providers.diagram import DiagramProvider
from assets.providers.web_image import WebImageProvider


def test_chart_provider_bar_chart(tmp_path):
    provider = ChartProvider()
    req = AssetRequest(
        id="test_bar_chart",
        kind=AssetKind.CHART,
        purpose="Quarterly revenue breakdown",
        spec={
            "chart_type": "bar",
            "title": "Revenue Q1-Q4",
            "labels": ["Q1", "Q2", "Q3", "Q4"],
            "data": [100, 150, 200, 260],
            "x_label": "Quarter",
            "y_label": "$ (Thousands)",
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    # Verify valid image
    with Image.open(result.path) as img:
        assert img.format == "PNG"
        assert img.size[0] > 0 and img.size[1] > 0


def test_graph_provider_math_function(tmp_path):
    provider = GraphProvider()
    req = AssetRequest(
        id="test_sine_wave",
        kind=AssetKind.GRAPH,
        purpose="Sine wave oscillation",
        spec={
            "expression": "sin(x)",
            "x_range": [-3.14159, 3.14159],
            "title": "f(x) = sin(x)",
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    with Image.open(result.path) as img:
        assert img.format == "PNG"


def test_code_snippet_provider(tmp_path):
    provider = CodeSnippetProvider()
    req = AssetRequest(
        id="test_code_img",
        kind=AssetKind.CODE_SNIPPET,
        purpose="Python example",
        spec={
            "language": "python",
            "content": "def greet(name: str):\n    return f'Hello, {name}!'\n\nprint(greet('World'))",
            "style": "monokai",
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    with Image.open(result.path) as img:
        assert img.format == "PNG"


def test_circuit_provider(tmp_path):
    provider = CircuitProvider()
    req = AssetRequest(
        id="test_circuit_schematic",
        kind=AssetKind.CIRCUIT,
        purpose="IoT Node Wiring",
        spec={
            "title": "ESP32 + BME280 Sensor",
            "components": [
                {"type": "ESP32", "id": "MCU1"},
                {"type": "BME280", "id": "SEN1"},
            ],
            "connections": [
                ["SEN1.VCC", "MCU1.3V3"],
                ["SEN1.GND", "MCU1.GND"],
                ["SEN1.SDA", "MCU1.GPIO21"],
                ["SEN1.SCL", "MCU1.GPIO22"],
            ],
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    with Image.open(result.path) as img:
        assert img.format == "PNG"


def test_diagram_provider(tmp_path):
    provider = DiagramProvider()
    req = AssetRequest(
        id="test_arch_diagram",
        kind=AssetKind.DIAGRAM,
        purpose="Microservice Pipeline",
        spec={
            "title": "Data Ingestion Pipeline",
            "nodes": [
                {"id": "Ingest", "label": "API Gateway"},
                {"id": "Queue", "label": "Kafka Broker"},
                {"id": "Worker", "label": "Processor Swarm"},
            ],
            "edges": [
                ["Ingest", "Queue", "Publish"],
                ["Queue", "Worker", "Consume"],
            ],
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    with Image.open(result.path) as img:
        assert img.format == "PNG"


def test_web_image_provider_placeholder(tmp_path):
    provider = WebImageProvider()
    req = AssetRequest(
        id="test_web_img",
        kind=AssetKind.WEB_IMAGE,
        purpose="Hero background",
        spec={
            "query": "Modern Cloud Data Center",
        },
    )
    result = provider.resolve(req, tmp_path)
    assert result.status == AssetStatus.RESOLVED
    assert result.path is not None
    assert Path(result.path).exists()

    with Image.open(result.path) as img:
        assert img.format == "PNG"
