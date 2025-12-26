"""
Faithful-Indic: Gazette Summarization Streamlit App

A simple web interface for gazette summarization.

IMPORTANT: This app is intentionally simple and does NOT reuse 
the ML pipeline code from the notebooks. It provides:
- PDF upload functionality
- Text extraction display
- Placeholder summarization

Author: Faithful-Indic Team
"""

import streamlit as st
import pdfplumber
from io import BytesIO
from typing import Optional
import re

# Page configuration
st.set_page_config(
    page_title="Faithful-Indic: Gazette Summarizer",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #64748B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #F1F5F9;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .summary-box {
        background-color: #ECFDF5;
        border-left: 4px solid #10B981;
        padding: 1rem;
        border-radius: 5px;
    }
    .source-box {
        background-color: #FEF3C7;
        border-left: 4px solid #F59E0B;
        padding: 1rem;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract text from uploaded PDF file.
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        
    Returns:
        Extracted text string
    """
    text = ""
    try:
        with pdfplumber.open(BytesIO(uploaded_file.read())) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
    except Exception as e:
        st.error(f"Error extracting PDF text: {str(e)}")
        return ""
    
    return text.strip()


def placeholder_summarize(text: str, max_length: int = 200) -> str:
    """
    Placeholder summarization function.
    
    In production, this would call the Faithful-Indic model.
    For now, it performs simple extractive summarization.
    
    Args:
        text: Input text to summarize
        max_length: Maximum number of words in summary
        
    Returns:
        Summary text
    """
    if not text:
        return "No text provided for summarization."
    
    # Simple extractive approach: take key sentences
    sentences = re.split(r'[.!?।]', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    if not sentences:
        return text[:500] + "..."
    
    # Look for key patterns (notification numbers, dates, etc.)
    key_patterns = [
        r'G\.?S\.?R\.?',
        r'S\.?O\.?',
        r'NOTIFICATION',
        r'hereby',
        r'exercise of',
        r'Section',
        r'appointed',
        r'Survey No',
    ]
    
    important_sentences = []
    for sent in sentences:
        for pattern in key_patterns:
            if re.search(pattern, sent, re.IGNORECASE):
                important_sentences.append(sent)
                break
    
    # If no key sentences found, take first few
    if not important_sentences:
        important_sentences = sentences[:3]
    
    # Join and truncate
    summary = '. '.join(important_sentences[:5])
    words = summary.split()
    if len(words) > max_length:
        summary = ' '.join(words[:max_length]) + "..."
    
    return summary


def detect_archetype(text: str) -> str:
    """
    Detect notification archetype from text.
    
    Returns one of: Service, Land, Statutory, Financial, General
    """
    text_lower = text.lower()
    
    archetype_keywords = {
        'Service': ['appoint', 'transfer', 'promotion', 'officer', 'ias', 'ips'],
        'Land': ['land', 'survey', 'acquisition', 'hectare', 'village', 'compensation'],
        'Statutory': ['act', 'section', 'rule', 'amendment', 'statutory'],
        'Financial': ['rupees', 'rs.', 'amount', 'budget', 'grant', 'crore', 'lakh'],
        'General': ['notification', 'order']
    }
    
    scores = {}
    for archetype, keywords in archetype_keywords.items():
        scores[archetype] = sum(1 for kw in keywords if kw in text_lower)
    
    return max(scores, key=scores.get)


def count_anchors(text: str) -> dict:
    """Count critical anchors in text."""
    patterns = {
        'Dates': r'\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)',
        'GSR/SO': r'[GS]\.?[SO]\.?R\.?\s*\d+',
        'Sections': r'[Ss]ection\s+\d+',
        'Amounts': r'Rs\.?\s*[\d,]+',
        'Survey Nos': r'[Ss]urvey\s+[Nn]o\.?\s*\d+'
    }
    
    counts = {}
    for name, pattern in patterns.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        counts[name] = len(matches)
    
    return counts


# Main app
def main():
    # Header
    st.markdown('<p class="main-header">📜 Faithful-Indic</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Gazette Summarization with Legal Fidelity</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        max_summary_length = st.slider(
            "Max Summary Words",
            min_value=50,
            max_value=300,
            value=150,
            step=25
        )
        
        st.divider()
        
        st.header("📊 About")
        st.markdown("""
        **Faithful-Indic** is a framework for gazette summarization 
        that prioritizes legal fidelity over fluency.
        
        **Features:**
        - Trinity Signal Fusion
        - Archetype-aware summarization
        - Entity preservation
        
        **Paper:** *Faithful-Indic: A Trinity-Fusion Framework*
        """)
        
        st.divider()
        
        st.header("📌 Archetypes")
        archetypes = {
            "C0: Service": "Appointments, transfers",
            "C1: Land": "Survey, acquisition",
            "C2: Statutory": "Acts, penalties",
            "C3: Financial": "Budgets, grants",
            "C4: General": "Announcements"
        }
        for name, desc in archetypes.items():
            st.markdown(f"**{name}** - {desc}")
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📤 Upload Gazette")
        
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload a gazette notification PDF"
        )
        
        # Or enter text directly
        st.markdown("**Or paste text directly:**")
        manual_text = st.text_area(
            "Enter gazette text",
            height=200,
            placeholder="Paste gazette notification text here..."
        )
    
    with col2:
        st.header("📝 Extracted Text")
        
        source_text = ""
        
        if uploaded_file:
            with st.spinner("Extracting text from PDF..."):
                source_text = extract_text_from_pdf(uploaded_file)
                # Reset file pointer for potential re-read
                uploaded_file.seek(0)
        elif manual_text:
            source_text = manual_text
        
        if source_text:
            st.markdown('<div class="source-box">', unsafe_allow_html=True)
            st.text_area(
                "Source Text",
                source_text[:2000] + ("..." if len(source_text) > 2000 else ""),
                height=200,
                disabled=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Show metrics
            st.markdown("**📊 Document Statistics:**")
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Words", len(source_text.split()))
            with col_b:
                st.metric("Characters", len(source_text))
            with col_c:
                archetype = detect_archetype(source_text)
                st.metric("Archetype", archetype)
        else:
            st.info("👆 Upload a PDF or paste text to begin")
    
    # Summarization section
    st.divider()
    
    if source_text:
        st.header("🎯 Generate Summary")
        
        if st.button("📝 Summarize", type="primary", use_container_width=True):
            with st.spinner("Generating faithful summary..."):
                # Generate summary
                summary = placeholder_summarize(source_text, max_summary_length)
                
                # Display summary
                st.markdown("### Summary")
                st.markdown('<div class="summary-box">', unsafe_allow_html=True)
                st.write(summary)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Show comparison metrics
                st.markdown("### 📊 Fidelity Metrics")
                
                col1, col2, col3, col4 = st.columns(4)
                
                # Count anchors in source and summary
                source_anchors = count_anchors(source_text)
                summary_anchors = count_anchors(summary)
                
                total_source = sum(source_anchors.values())
                total_summary = sum(summary_anchors.values())
                
                with col1:
                    preservation = (total_summary / total_source * 100) if total_source > 0 else 100
                    st.metric("Entity Preservation", f"{preservation:.0f}%")
                
                with col2:
                    compression = len(summary.split()) / len(source_text.split()) * 100
                    st.metric("Compression", f"{compression:.0f}%")
                
                with col3:
                    archetype = detect_archetype(source_text)
                    st.metric("Archetype", archetype)
                
                with col4:
                    st.metric("Summary Words", len(summary.split()))
                
                # Anchor breakdown
                with st.expander("📌 Anchor Analysis"):
                    anchor_df_data = {
                        'Anchor Type': list(source_anchors.keys()),
                        'In Source': list(source_anchors.values()),
                        'In Summary': list(summary_anchors.values())
                    }
                    st.table(anchor_df_data)
                
                # Warning for production
                st.info("""
                ⚠️ **Note:** This is a placeholder summarization. 
                The full Faithful-Indic model with PPO-based generation 
                would be used in production for higher fidelity.
                """)
    
    # Footer
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #64748B; font-size: 0.9rem;">
        Faithful-Indic: Trinity-Fusion Framework for Gazette Summarization<br>
        Research implementation • Not for production use
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
