"""Streamlit web interface for Enterprise Knowledge Copilot."""
import logging
import sys
from pathlib import Path

import streamlit as st

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.rag.engine import get_rag_engine
from src.document_loaders import load_documents

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(
    page_title=settings.APP_NAME,
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .bot-message {
        background-color: #f5f5f5;
        border-left: 4px solid #4caf50;
    }
    .source-box {
        background-color: #fff3e0;
        border-radius: 0.3rem;
        padding: 0.5rem;
        margin: 0.3rem 0;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "rag_engine" not in st.session_state:
        st.session_state.rag_engine = get_rag_engine()
    
    if "documents_loaded" not in st.session_state:
        st.session_state.documents_loaded = False


def render_sidebar():
    """Render sidebar with controls."""
    with st.sidebar:
        st.markdown("## 📁 Document Management")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload documents",
            type=["pdf", "txt", "md", "docx"],
            accept_multiple_files=True,
        )
        
        if uploaded_files and st.button("Process Documents"):
            with st.spinner("Processing documents..."):
                # Save uploaded files
                for uploaded_file in uploaded_files:
                    file_path = Path(settings.DATA_DIR) / uploaded_file.name
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getvalue())
                
                # Load and index
                documents = load_documents(settings.DATA_DIR)
                st.session_state.rag_engine.index_documents(documents)
                st.session_state.documents_loaded = True
                st.success(f"✅ Processed {len(documents)} documents")
        
        # Load sample data button
        if not st.session_state.documents_loaded:
            if st.button("📚 Load Sample Data"):
                with st.spinner("Loading sample data..."):
                    load_sample_data()
                    st.session_state.documents_loaded = True
                    st.success("✅ Sample data loaded")
        
        st.markdown("---")
        
        # Engine stats
        st.markdown("## ⚙️ Engine Stats")
        stats = st.session_state.rag_engine.get_stats()
        st.json(stats)
        
        st.markdown("---")
        
        # Actions
        st.markdown("## 🛠️ Actions")
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.session_state.rag_engine.clear_memory()
            st.rerun()
        
        if st.button("📊 Show Stats"):
            st.json(st.session_state.rag_engine.get_stats())


def load_sample_data():
    """Load sample documents for demo."""
    sample_dir = Path(settings.DATA_DIR)
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample HR policy document
    hr_policy = sample_dir / "hr_policy.txt"
    hr_policy.write_text("""
COMPANY HR POLICY

1. WORKING HOURS
Standard working hours are 9:00 AM to 6:00 PM, Monday to Friday.
Employees are entitled to a 1-hour lunch break.
Flexible working arrangements may be approved by managers.

2. LEAVE POLICY
Annual Leave: 15 days per year
Sick Leave: 10 days per year
Public Holidays: As per company calendar
Maternity Leave: 6 months
Paternity Leave: 2 weeks

3. REMOTE WORK
Employees may work remotely up to 2 days per week with manager approval.
All remote work must be logged in the HR system.

4. PERFORMANCE REVIEWS
Reviews conducted annually in December.
360-degree feedback from peers, managers, and direct reports.
""")
    
    # Create sample IT policy document
    it_policy = sample_dir / "it_policy.txt"
    it_policy.write_text("""
IT SECURITY POLICY

1. PASSWORD REQUIREMENTS
Minimum 12 characters
Must include uppercase, lowercase, numbers, and symbols
Changed every 90 days
No password reuse for 5 cycles

2. DATA CLASSIFICATION
Public: No restrictions
Internal: Company employees only
Confidential: Need-to-know basis
Restricted: Executive approval required

3. DEVICE MANAGEMENT
All devices must be enrolled in MDM
Automatic updates required
Screen lock after 5 minutes
Encryption required for all storage

4. INCIDENT RESPONSE
Report security incidents within 1 hour
IT Security team available 24/7
Incident escalation to CISO within 4 hours
""")
    
    # Load and index
    documents = load_documents(str(sample_dir))
    st.session_state.rag_engine.index_documents(documents)


def render_chat():
    """Render chat interface."""
    st.markdown('<div class="main-header">🤖 Enterprise Knowledge Copilot</div>', 
                unsafe_allow_html=True)
    st.markdown("*Ask me anything about company policies, documents, and knowledge*")
    
    # Display chat messages
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        sources = message.get("sources", [])
        
        if role == "user":
            st.markdown(f'''
                <div class="chat-message user-message">
                    <strong>👤 You</strong><br>{content}
                </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown(f'''
                <div class="chat-message bot-message">
                    <strong>🤖 Copilot</strong><br>{content}
                </div>
            ''', unsafe_allow_html=True)
            
            # Show sources if available
            if sources:
                with st.expander("📚 Sources"):
                    for i, source in enumerate(sources, 1):
                        st.markdown(f'''
                            <div class="source-box">
                                <strong>Source {i}:</strong> {source.get('source', 'Unknown')} 
                                (Page {source.get('page', 'N/A')})<br>
                                {source.get('content', '')[:200]}...
                            </div>
                        ''', unsafe_allow_html=True)
    
    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
        })
        
        # Get bot response
        with st.spinner("Thinking..."):
            try:
                result = st.session_state.rag_engine.query(prompt)
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result.get("sources", []),
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Sorry, I encountered an error: {str(e)}",
                })
        
        st.rerun()


def main():
    """Main application entry point."""
    init_session_state()
    render_sidebar()
    render_chat()


if __name__ == "__main__":
    main()
