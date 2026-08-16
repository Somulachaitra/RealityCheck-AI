from pathlib import Path

from pypdf import PdfReader


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from all readable pages of a PDF.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Combined text from the PDF.

    Raises:
        FileNotFoundError: If the PDF does not exist.
        ValueError: If the file is not a PDF or no readable text is found.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "The selected file is not a PDF."
        )

    reader = PdfReader(str(path))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""

        except Exception as error:
            print(
                f"Warning: Could not read page {page_number}: {error}"
            )
            text = ""

        text = text.strip()

        if text:
            pages.append(text)

    combined_text = "\n\n".join(pages).strip()

    if not combined_text:
        raise ValueError(
            "No readable text was found in the PDF."
        )

    return combined_text