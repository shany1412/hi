"""DOCX Parser - Extract text from Word documents."""

from pathlib import Path
from typing import Any, Dict, List

from app.utils.logger import get_logger

logger = get_logger(__name__)


class DOCXParser:
    """Parser for Microsoft Word documents (.docx)."""

    @staticmethod
    def parse(file_path: str) -> Dict[str, Any]:
        """
        Parse Word document and extract text.

        Args:
            file_path: Path to the Word document.

        Returns:
            Dictionary with 'text', 'metadata', 'tables' keys.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"DOCX file not found: {file_path}")

        if file_path.suffix.lower() not in [".docx", ".doc"]:
            raise ValueError(f"File is not a Word document: {file_path}")

        logger.info(f"Parsing DOCX: {file_path.name}")

        try:
            import docx

            doc = docx.Document(file_path)

            text_parts = []
            paragraphs_info = []

            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    text_parts.append(text)
                    paragraphs_info.append({
                        "text": text,
                        "style": para.style.name if para.style else None,
                    })

            tables_data = []
            for table_idx, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                tables_data.append({
                    "table_index": table_idx,
                    "rows": len(table.rows),
                    "columns": len(table.columns) if table.rows else 0,
                    "data": table_data,
                })

            core_props = doc.core_properties

            result = {
                "text": "\n\n".join(text_parts),
                "paragraphs": paragraphs_info,
                "tables": tables_data,
                "metadata": {
                    "title": core_props.title or "",
                    "author": core_props.author or "",
                    "subject": core_props.subject or "",
                    "keywords": core_props.keywords or "",
                    "created": core_props.created.isoformat() if core_props.created else None,
                    "modified": core_props.modified.isoformat() if core_props.modified else None,
                    "paragraph_count": len(doc.paragraphs),
                    "table_count": len(doc.tables),
                    "file_name": file_path.name,
                    "file_size": file_path.stat().st_size,
                },
            }

            logger.info(
                f"DOCX parsed: {len(text_parts)} paragraphs, {len(tables_data)} tables"
            )
            return result

        except ImportError:
            logger.error("python-docx not installed. Install with: pip install python-docx")
            raise
        except Exception as e:
            logger.error(f"Failed to parse DOCX: {e}")
            raise

    @staticmethod
    def extract_paragraphs(file_path: str) -> List[Dict[str, str]]:
        """
        Extract paragraphs with styling information.

        Args:
            file_path: Path to the Word document.

        Returns:
            List of paragraph dicts with 'text' and 'style' keys.
        """
        try:
            import docx

            doc = docx.Document(file_path)
            paragraphs = []

            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    paragraphs.append({
                        "text": text,
                        "style": para.style.name if para.style else "Normal",
                    })

            return paragraphs

        except Exception as e:
            logger.error(f"Failed to extract paragraphs: {e}")
            return []

    @staticmethod
    def extract_tables(file_path: str) -> List[List[List[str]]]:
        """
        Extract all tables from the document.

        Args:
            file_path: Path to the Word document.

        Returns:
            List of tables, each table is a list of rows, each row is a list of cell texts.
        """
        try:
            import docx

            doc = docx.Document(file_path)
            tables = []

            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                tables.append(table_data)

            logger.info(f"Extracted {len(tables)} tables from DOCX")
            return tables

        except Exception as e:
            logger.error(f"Failed to extract tables: {e}")
            return []

    @staticmethod
    def get_metadata(file_path: str) -> Dict[str, Any]:
        """
        Get document metadata without full parsing.

        Args:
            file_path: Path to the Word document.

        Returns:
            Dictionary with document properties.
        """
        try:
            import docx

            doc = docx.Document(file_path)
            core = doc.core_properties

            return {
                "title": core.title or "",
                "author": core.author or "",
                "subject": core.subject or "",
                "keywords": core.keywords or "",
                "comments": core.comments or "",
                "created": core.created.isoformat() if core.created else None,
                "modified": core.modified.isoformat() if core.modified else None,
                "last_modified_by": core.last_modified_by or "",
                "revision": core.revision,
                "paragraph_count": len(doc.paragraphs),
                "table_count": len(doc.tables),
            }

        except Exception as e:
            logger.error(f"Failed to get metadata: {e}")
            return {}