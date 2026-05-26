from pypdf import PdfReader


def extract_text_from_pdf(
    pdf_path: str
):

    try:

        reader = PdfReader(
            pdf_path
        )

        text = ""

        for page in reader.pages:

            extracted = (
                page.extract_text()
            )

            if extracted:

                text += (
                    extracted + "\n"
                )

        return text

    except Exception as e:

        print(
            "PDF ERROR:",
            str(e)
        )

        return None