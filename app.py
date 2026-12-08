import streamlit as st

from extractors import extract_document


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="RAG Document Extractor",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("📚 RAG Document Extraction System")

st.write(
    """
    Upload different document formats and extract
    their text using Python document extraction libraries.
    """
)

st.divider()


# ==========================================
# SUPPORTED FILE FORMATS
# ==========================================

SUPPORTED_FORMATS = [
    "pdf",
    "txt",
    "json",
    "docx",
    "pptx",
    "rtf",
    "csv",
    "xlsx",
    "html",
    "htm",
    "md"
]


# ==========================================
# FILE UPLOADER
# ==========================================

uploaded_files = st.file_uploader(
    "Upload your documents",
    type=SUPPORTED_FORMATS,
    accept_multiple_files=True
)


# ==========================================
# PROCESS DOCUMENTS
# ==========================================

if uploaded_files:

    st.success(
        f"{len(uploaded_files)} document(s) uploaded successfully."
    )

    for index, uploaded_file in enumerate(
        uploaded_files
    ):

        st.divider()

        st.subheader(
            f"📄 {uploaded_file.name}"
        )

        try:

            # Read uploaded file
            file_bytes = uploaded_file.getvalue()

            # Extract document content
            result = extract_document(
                uploaded_file.name,
                file_bytes
            )

            extracted_text = result["text"]

            # ==================================
            # DOCUMENT STATISTICS
            # ==================================

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "File Type",
                    result["file_type"]
                )

            with col2:

                st.metric(
                    "Total Words",
                    result["total_words"]
                )

            with col3:

                st.metric(
                    "Total Characters",
                    result["total_characters"]
                )

            with col4:

                st.metric(
                    "Pages / Slides",
                    len(result["pages"])
                    if result["pages"]
                    else "N/A"
                )

            # ==================================
            # EMPTY DOCUMENT CHECK
            # ==================================

            if not extracted_text.strip():

                st.warning(
                    "No readable text found in this document."
                )

                continue

            st.success(
                "Text extraction completed successfully!"
            )

            # ==================================
            # PAGE / SLIDE-WISE DISPLAY
            # ==================================

            if result["pages"]:

                if result["file_type"] == "PDF":

                    st.write(
                        "### Extracted PDF Pages"
                    )

                elif result["file_type"] == "PPTX":

                    st.write(
                        "### Extracted PowerPoint Slides"
                    )

                else:

                    st.write(
                        "### Extracted Content"
                    )

                for page in result["pages"]:

                    page_number = page["page_number"]

                    with st.expander(
                        f"Page / Slide {page_number}"
                    ):

                        if page["text"].strip():

                            st.text(
                                page["text"]
                            )

                        else:

                            st.warning(
                                "No text found in this section."
                            )

            # ==================================
            # OTHER DOCUMENT CONTENT DISPLAY
            # ==================================

            else:

                st.write(
                    "### Extracted Document Content"
                )

                st.text_area(
                    "Extracted Text",
                    extracted_text,
                    height=350,
                    key=f"document_{index}"
                )

            # ==================================
            # DOWNLOAD EXTRACTED TEXT
            # ==================================

            st.download_button(
                label="⬇ Download Extracted Text",

                data=extracted_text,

                file_name=(
                    uploaded_file.name.rsplit(".", 1)[0]
                    + "_extracted.txt"
                ),

                mime="text/plain",

                key=f"download_{index}"
            )

        except Exception as error:

            st.error(
                f"Error processing {uploaded_file.name}: {error}"
            )


else:

    st.info(
        "Please upload a document to begin extraction."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "RAG Document Processing | Python + "
    "PyMuPDF + Streamlit + Document Extraction Libraries"
)
