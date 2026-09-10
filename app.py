import streamlit as st
import hashlib
import time

from src.text_utils import (
    clean_text,
    word_count,
    sentence_count,
    paragraph_count,
)

from src.ai_detector import (
    analyze_ai_likelihood
)

from src.plagiarism_detector import (
    compare_documents,
    find_matching_passages,
)

from src.rewriter import (
    rewrite_with_ollama,
    ollama_available,
)

from src.report_generator import (
    generate_docx,
    generate_pdf_report,
    generate_txt_report,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Text & Plagiarism Detector",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 5px;
}

.subtitle {
    color: #64748b;
    font-size: 17px;
    margin-bottom: 25px;
}

.metric-card {
    padding: 20px;
    border-radius: 14px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
}

.result-high {
    color: #dc2626;
    font-weight: 700;
}

.result-medium {
    color: #f59e0b;
    font-weight: 700;
}

.result-low {
    color: #16a34a;
    font-weight: 700;
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# TITLE
# ============================================================

st.markdown(
    '<div class="main-title">'
    '🔎 AI Text & Plagiarism Detector'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Real-time linguistic analysis, document similarity '
    'checking, writing assistance, and report generation.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "rewritten_text" not in st.session_state:
    st.session_state.rewritten_text = ""

if "reference_documents" not in st.session_state:
    st.session_state.reference_documents = {}


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("⚙️ Settings")

    threshold = st.slider(
        "Similarity threshold",
        min_value=0.50,
        max_value=0.95,
        value=0.70,
        step=0.05,
        help=(
            "Passages with similarity at or above "
            "this threshold will be displayed."
        )
    )

    chunk_size = st.slider(
        "Comparison chunk size",
        min_value=30,
        max_value=120,
        value=60,
        step=10
    )

    st.divider()

    st.subheader("Rewriter")

    rewrite_style = st.selectbox(
        "Writing style",
        [
            "Natural academic",
            "Professional",
            "Clear and concise",
            "Conversational",
            "Simple English",
        ]
    )

    ollama_model = st.text_input(
        "Ollama model",
        value="llama3.1"
    )

    if ollama_available():

        st.success(
            "Ollama is connected."
        )

    else:

        st.warning(
            "Ollama is not running. "
            "The detector still works, but rewriting "
            "requires Ollama."
        )


# ============================================================
# INPUT
# ============================================================

st.header("1️⃣ Document")

input_mode = st.radio(
    "Choose input",
    [
        "Paste text",
        "Upload document"
    ],
    horizontal=True
)


text = ""


if input_mode == "Paste text":

    text = st.text_area(
        "Enter text",
        height=320,
        placeholder=(
            "Paste your article, assignment, manuscript, "
            "email, or other text here..."
        )
    )

else:

    uploaded_file = st.file_uploader(
        "Upload document",
        type=[
            "txt",
            "pdf",
            "docx"
        ],
        help="Supported formats: TXT, PDF and DOCX."
    )

    if uploaded_file:

        filename = uploaded_file.name.lower()

        try:

            if filename.endswith(".txt"):

                text = uploaded_file.read().decode(
                    "utf-8",
                    errors="ignore"
                )

            elif filename.endswith(".pdf"):

                import fitz

                pdf = fitz.open(
                    stream=uploaded_file.read(),
                    filetype="pdf"
                )

                pages = []

                for page in pdf:
                    pages.append(
                        page.get_text()
                    )

                text = "\n\n".join(pages)

                pdf.close()

            elif filename.endswith(".docx"):

                from docx import Document

                document = Document(
                    uploaded_file
                )

                paragraphs = [
                    p.text
                    for p in document.paragraphs
                    if p.text.strip()
                ]

                text = "\n\n".join(
                    paragraphs
                )

        except Exception as error:

            st.error(
                f"Could not read document: {error}"
            )


text = clean_text(text)


# ============================================================
# REFERENCE DOCUMENTS
# ============================================================

st.header("2️⃣ Reference Corpus")

reference_files = st.file_uploader(
    "Upload documents to compare against",
    type=[
        "txt",
        "pdf",
        "docx"
    ],
    accept_multiple_files=True,
    help=(
        "These documents form the comparison corpus. "
        "The application does not automatically search "
        "the entire internet."
    )
)


def extract_file_text(file):

    filename = file.name.lower()

    if filename.endswith(".txt"):

        return file.read().decode(
            "utf-8",
            errors="ignore"
        )

    if filename.endswith(".pdf"):

        import fitz

        pdf = fitz.open(
            stream=file.read(),
            filetype="pdf"
        )

        text_parts = []

        for page in pdf:
            text_parts.append(
                page.get_text()
            )

        pdf.close()

        return "\n\n".join(
            text_parts
        )

    if filename.endswith(".docx"):

        from docx import Document

        document = Document(file)

        return "\n\n".join(
            p.text
            for p in document.paragraphs
            if p.text.strip()
        )

    return ""


references = {}

if reference_files:

    for reference_file in reference_files:

        try:

            references[
                reference_file.name
            ] = extract_file_text(
                reference_file
            )

        except Exception as error:

            st.warning(
                f"Could not read "
                f"{reference_file.name}: {error}"
            )

    st.session_state.reference_documents = references

    st.success(
        f"{len(references)} reference "
        f"document(s) loaded."
    )

elif st.session_state.reference_documents:

    references = (
        st.session_state.reference_documents
    )


# ============================================================
# LIVE ANALYSIS
# ============================================================

if text:

    st.header("3️⃣ Real-Time Analysis")

    # Prevent needless recalculation for unchanged text.
    text_hash = hashlib.md5(
        text.encode("utf-8")
    ).hexdigest()

    previous_hash = st.session_state.get(
        "last_text_hash"
    )

    if text_hash != previous_hash:

        with st.spinner(
            "Updating analysis..."
        ):

            ai_result = analyze_ai_likelihood(
                text
            )

            plagiarism_results = (
                compare_documents(
                    text,
                    references
                )
            )

            matches = (
                find_matching_passages(
                    text,
                    references,
                    threshold=threshold,
                    chunk_size=chunk_size
                )
            )

        st.session_state.analysis = {
            "text": text,
            "ai_result": ai_result,
            "plagiarism_results":
                plagiarism_results,
            "matches": matches,
        }

        st.session_state.last_text_hash = (
            text_hash
        )

    else:

        data = st.session_state.analysis

        ai_result = data["ai_result"]
        plagiarism_results = (
            data["plagiarism_results"]
        )
        matches = data["matches"]


    # ========================================================
    # TOP METRICS
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Words",
            word_count(text)
        )

    with col2:

        st.metric(
            "Sentences",
            sentence_count(text)
        )

    with col3:

        st.metric(
            "Paragraphs",
            paragraph_count(text)
        )

    with col4:

        if ai_result["score"] is None:

            st.metric(
                "AI-like indicator",
                "N/A"
            )

        else:

            st.metric(
                "AI-like indicator",
                f"{ai_result['score']}%"
            )


    # ========================================================
    # AI ANALYSIS
    # ========================================================

    st.subheader("🤖 AI-Likelihood Analysis")

    ai_col1, ai_col2 = st.columns(
        [1, 2]
    )

    with ai_col1:

        if ai_result["score"] is not None:

            st.progress(
                int(
                    ai_result["score"]
                )
            )

            st.write(
                f"**Indicator:** "
                f"{ai_result['score']}%"
            )

        else:

            st.info(
                "Not enough text."
            )

    with ai_col2:

        st.write(
            f"**Assessment:** "
            f"{ai_result['label']}"
        )

        st.write(
            f"**Confidence:** "
            f"{ai_result['confidence']}"
        )

        st.warning(
            ai_result["warning"]
        )


    # ========================================================
    # LINGUISTIC FEATURES
    # ========================================================

    st.subheader(
        "📐 Linguistic Features"
    )

    features = ai_result.get(
        "features",
        {}
    )

    feature_columns = st.columns(4)

    feature_items = list(
        features.items()
    )

    for index, (
        key,
        value
    ) in enumerate(feature_items):

        with feature_columns[
            index % 4
        ]:

            st.metric(
                key.replace(
                    "_",
                    " "
                ).title(),
                value
            )


    # ========================================================
    # PLAGIARISM
    # ========================================================

    st.subheader(
        "📚 Similarity / Plagiarism Check"
    )

    if not references:

        st.info(
            "Upload reference documents to "
            "perform similarity checking."
        )

    elif plagiarism_results:

        for result in plagiarism_results:

            similarity = result[
                "similarity"
            ]

            if similarity >= 80:
                status = "🔴 High"

            elif similarity >= 60:
                status = "🟠 Moderate"

            elif similarity >= 40:
                status = "🟡 Some similarity"

            else:
                status = "🟢 Low"

            st.write(
                f"**{result['source']}** — "
                f"**{similarity}%** — {status}"
            )

            st.progress(
                min(
                    1.0,
                    similarity / 100
                )
            )

    else:

        st.info(
            "No similarity results available."
        )


    # ========================================================
    # MATCHING PASSAGES
    # ========================================================

    st.subheader(
        "🔍 Potential Matching Passages"
    )

    if matches:

        for index, match in enumerate(
            matches,
            1
        ):

            with st.expander(
                f"Match {index} — "
                f"{match['source']} — "
                f"{match['similarity']}%"
            ):

                st.markdown(
                    "**Submitted passage**"
                )

                st.info(
                    match[
                        "submitted_passage"
                    ]
                )

                st.markdown(
                    "**Reference passage**"
                )

                st.warning(
                    match[
                        "matched_passage"
                    ]
                )

    else:

        st.success(
            "No passages exceeded the selected "
            "similarity threshold."
        )


    # ========================================================
    # REWRITER
    # ========================================================

    st.divider()

    st.header(
        "4️⃣ Writing Assistant"
    )

    st.write(
        "Rewrite the document to improve clarity, "
        "readability, sentence variety, and natural "
        "expression while preserving its meaning."
    )

    rewrite_col1, rewrite_col2 = st.columns(
        2
    )

    with rewrite_col1:

        if st.button(
            "✨ Generate Rewrite",
            type="primary",
            use_container_width=True
        ):

            if not ollama_available():

                st.error(
                    "Ollama is not running. "
                    "Install Ollama and start the "
                    "local service first."
                )

            else:

                with st.spinner(
                    "Generating revised text..."
                ):

                    try:

                        rewritten = (
                            rewrite_with_ollama(
                                text,
                                style=rewrite_style,
                                model=ollama_model
                            )
                        )

                        st.session_state[
                            "rewritten_text"
                        ] = rewritten

                    except Exception as error:

                        st.error(
                            "Rewrite failed: "
                            + str(error)
                        )


    with rewrite_col2:

        if st.session_state[
            "rewritten_text"
        ]:

            st.success(
                "Rewrite generated."
            )


    rewritten_text = (
        st.session_state[
            "rewritten_text"
        ]
    )


    if rewritten_text:

        original_col, rewritten_col = (
            st.columns(2)
        )

        with original_col:

            st.subheader(
                "Original"
            )

            st.text_area(
                "Original text",
                value=text,
                height=500,
                disabled=True,
                label_visibility="collapsed"
            )

        with rewritten_col:

            st.subheader(
                "Rewritten"
            )

            edited_rewrite = st.text_area(
                "Rewritten text",
                value=rewritten_text,
                height=500,
                key="rewrite_editor",
                label_visibility="collapsed"
            )

            # Keep edits.
            st.session_state[
                "rewritten_text"
            ] = edited_rewrite


        # ====================================================
        # DOWNLOAD WORD
        # ====================================================

        docx_data = generate_docx(
            original_text=text,
            rewritten_text=st.session_state[
                "rewritten_text"
            ],
            title="Rewritten Document"
        )

        st.download_button(
            "📄 Download New Word File",
            data=docx_data,
            file_name=(
                "rewritten_document.docx"
            ),
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
            use_container_width=True
        )


    # ========================================================
    # REPORTS
    # ========================================================

    st.divider()

    st.header(
        "5️⃣ Download Reports"
    )

    current_rewrite = (
        st.session_state[
            "rewritten_text"
        ]
    )

    pdf_data = generate_pdf_report(
        text=text,
        ai_result=ai_result,
        plagiarism_results=plagiarism_results,
        matches=matches,
        rewritten_text=current_rewrite
    )

    txt_data = generate_txt_report(
        text=text,
        ai_result=ai_result,
        plagiarism_results=plagiarism_results,
        matches=matches
    )

    report_col1, report_col2 = (
        st.columns(2)
    )

    with report_col1:

        st.download_button(
            "📥 Download PDF Report",
            data=pdf_data,
            file_name=(
                "ai_plagiarism_report.pdf"
            ),
            mime="application/pdf",
            use_container_width=True
        )

    with report_col2:

        st.download_button(
            "📥 Download TXT Report",
            data=txt_data,
            file_name=(
                "ai_plagiarism_report.txt"
            ),
            mime="text/plain",
            use_container_width=True
        )


else:

    st.info(
        "Enter text or upload a document to begin."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "AI Text & Plagiarism Detector — "
    "Research/educational prototype. "
    "AI-likelihood results are indicators, not proof "
    "of authorship. Similarity results require human review."
)
