import os

import pymupdf
import camelot

from docx import Document


class DocumentReader:

    def __init__(self):
        self.reader_map = {
            ".pdf": self.read_pdf,
            ".docx": self.read_docx
        }

    def read(self, file_path):

        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"File Not Found: {file_path}"
            )

        _, extension = os.path.splitext(file_path)
        extension = extension.lower()

        if extension not in self.reader_map:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        return self.reader_map[extension](file_path)

    # =========================================================
    # PDF
    # =========================================================

    def read_pdf(self, file_path):

        document = pymupdf.open(file_path)

        pages = []

        for page_number, page in enumerate(document, start=1):

            page_items = []

            # -------------------------------------------------
            # Extract Camelot tables first
            # -------------------------------------------------

            table_items = []

            try:

                tables = camelot.read_pdf(
                    file_path,
                    pages=str(page_number),
                    flavor="auto"
                )

                for table in tables:

                    df = table.df

                    if not self._is_valid_table(df):
                        continue

                    table_text = self._format_camelot_table(df)

                    if not table_text.strip():
                        continue

                    bbox = table.bbox

                    table_items.append({
                        "type": "table",
                        "bbox": bbox,
                        "y": bbox[1],
                        "text": table_text
                    })

            except Exception as exc:

                print(
                    f"Warning: Table extraction failed "
                    f"on page {page_number}: {exc}"
                )

            # -------------------------------------------------
            # Extract normal text blocks
            # -------------------------------------------------

            blocks = page.get_text("blocks")

            for block in blocks:

                block_bbox = block[:4]
                block_text = block[4]

                if not block_text or not block_text.strip():
                    continue

                # -------------------------------------------------
                # Skip text blocks that belong to a genuine table
                # -------------------------------------------------

                belongs_to_table = False

                for table in table_items:

                    if self._overlaps(
                        block_bbox,
                        table["bbox"]
                    ):
                        belongs_to_table = True
                        break

                if belongs_to_table:
                    continue

                page_items.append({
                    "type": "text",
                    "bbox": block_bbox,
                    "y": block_bbox[1],
                    "text": block_text.strip()
                })

            # -------------------------------------------------
            # Add valid tables
            # -------------------------------------------------

            page_items.extend(table_items)

            # -------------------------------------------------
            # Sort everything by vertical position
            # -------------------------------------------------

            page_items.sort(
                key=lambda item: item["y"]
            )

            # -------------------------------------------------
            # Build page text
            # -------------------------------------------------

            page_text_parts = []

            for item in page_items:

                page_text_parts.append(
                    item["text"]
                )

            pages.append(
                "\n".join(page_text_parts)
            )

        document.close()

        return "\n\n".join(pages)

    # =========================================================
    # Table validation
    # =========================================================

    def _is_valid_table(self, df):

        if df is None or df.empty:
            return False

        rows, columns = df.shape

        # A genuine table should have at least
        # two columns.
        if columns < 2:
            return False

        # Reject extremely small structures.
        if rows < 2:
            return False

        non_empty_cells = 0

        for value in df.values.flatten():

            if value is None:
                continue

            value = str(value).strip()

            if not value:
                continue

            if value.lower() == "nan":
                continue

            non_empty_cells += 1

        total_cells = rows * columns

        if non_empty_cells < max(
            4,
            total_cells * 0.25
        ):
            return False

        return True

    # =========================================================
    # Camelot table formatting
    # =========================================================

    def _format_camelot_table(self, df):

        rows = []

        for _, row in df.iterrows():

            fields = []

            for index, value in enumerate(row):

                if value is None:
                    continue

                value = str(value).strip()

                if not value:
                    continue

                if value.lower() == "nan":
                    continue

                fields.append(
                    f"{index}: {value}"
                )

            if fields:

                rows.append(
                    "Table Row:\n"
                    + "\n".join(fields)
                )

        if not rows:
            return ""

        return (
            "[TABLE]\n"
            + "\n\n".join(rows)
            + "\n[END TABLE]"
        )

    # =========================================================
    # DOCX
    # =========================================================

    def read_docx(self, file_path):

        document = Document(file_path)

        text_parts = []

        for element in document.element.body.iterchildren():

            # -----------------------------
            # Paragraph
            # -----------------------------

            if element.tag.endswith("}p"):

                paragraph_text = ""

                for node in element.iter():

                    if node.tag.endswith("}t"):
                        paragraph_text += node.text or ""

                if paragraph_text.strip():

                    text_parts.append(
                        paragraph_text.strip()
                    )

            # -----------------------------
            # Table
            # -----------------------------

            elif element.tag.endswith("}tbl"):

                table = next(
                    (
                        table
                        for table in document.tables
                        if table._tbl == element
                    ),
                    None
                )

                if table is None or not table.rows:
                    continue

                headers = [
                    cell.text.strip()
                    for cell in table.rows[0].cells
                ]

                rows = []

                for row in table.rows[1:]:

                    rows.append([
                        cell.text.strip()
                        for cell in row.cells
                    ])

                text_parts.append(
                    self._format_table(
                        headers,
                        rows
                    )
                )

        return "\n".join(text_parts)

    # =========================================================
    # DOCX table formatting
    # =========================================================

    def _format_table(self, headers, rows):

        table_text = "\n[TABLE]\n"

        table_text += " | ".join(
            str(header).strip()
            for header in headers
        )

        table_text += "\n"

        for row in rows:

            table_text += " | ".join(
                str(cell).strip()
                for cell in row
            )

            table_text += "\n"

        table_text += "[END TABLE]\n"

        return table_text

    # =========================================================
    # Bounding box overlap
    # =========================================================

    def _overlaps(self, block_bbox, table_bbox):

        bx0, by0, bx1, by1 = block_bbox
        tx0, ty0, tx1, ty1 = table_bbox

        overlap_x = max(
            0,
            min(bx1, tx1) - max(bx0, tx0)
        )

        overlap_y = max(
            0,
            min(by1, ty1) - max(by0, ty0)
        )

        block_area = (
            (bx1 - bx0)
            * (by1 - by0)
        )

        overlap_area = (
            overlap_x
            * overlap_y
        )

        if block_area <= 0:
            return False

        # Require substantial overlap before
        # removing a text block.
        return (
            overlap_area / block_area
        ) > 0.50