from app.pdf_extractor import extract_pdf_text


PDF_PATH = r"C:\Users\somula\OneDrive\Documents\test.pdf"


try:
    text = extract_pdf_text(PDF_PATH)

    print("\n========== PDF EXTRACTION TEST ==========")

    print("PDF successfully read.")
    print("Characters extracted:", len(text))

    print("\n---------- FIRST 2000 CHARACTERS ----------")
    print(text[:2000])

except Exception as error:
    print("\n❌ PDF extraction failed:")
    print(error)