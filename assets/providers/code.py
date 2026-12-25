"""
Google Sites Automation - Code Snippet Asset Provider
=====================================================
Renders syntax-highlighted code snippets to high-resolution image assets using Pygments and Pillow.
"""

from pathlib import Path
from typing import Dict, Any
from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer, TextLexer
from pygments.formatters.img import ImageFormatter

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from assets.providers.base import AssetProvider


class CodeSnippetProvider(AssetProvider):
    @property
    def name(self) -> str:
        return "CodeSnippetProvider (Pygments + PIL)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.CODE_SNIPPET

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec = request.spec
        code_content = spec.get("content", spec.get("code", ""))
        language = spec.get("language", "python").lower()
        style_name = spec.get("style", "monokai")
        line_numbers = spec.get("line_numbers", True)

        if not code_content:
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error="Code snippet content cannot be empty",
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{request.id}.png"

        try:
            try:
                lexer = get_lexer_by_name(language)
            except Exception:
                try:
                    lexer = guess_lexer(code_content)
                except Exception:
                    lexer = TextLexer()

            formatter = ImageFormatter(
                style=style_name,
                line_numbers=line_numbers,
                font_size=16,
                line_pad=6,
            )

            img_bytes = highlight(code_content, lexer, formatter)
            with open(out_path, "wb") as f:
                f.write(img_bytes)

            return AssetResult(
                id=request.id,
                status=AssetStatus.RESOLVED,
                path=str(out_path.resolve()),
                metadata={
                    "language": language,
                    "style": style_name,
                    "code_length": len(code_content),
                    "code_snippet": code_content,
                },
            )

        except Exception as e:
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Code snippet rendering error: {str(e)}",
            )
