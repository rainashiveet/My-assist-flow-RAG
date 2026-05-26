import streamlit as st
import pandas as pd
import time
import datetime
import os

# --- new imports for RAG ---
from langchain_community.document_loaders import CSVLoader
from langchain_community.embeddings import HuggingFaceEmbeddings  # Local Embeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.text_splitter import RecursiveCharacterTextSplitter

# --- Utilities & Configuration ---
st.set_page_config(page_title="AssistFlow AI", page_icon="🤖", layout="wide")

# --- 1. Session State Setup ---
if "tickets" not in st.session_state:
    st.session_state.tickets = []

if "ticket_counter" not in st.session_state:
    st.session_state.ticket_counter = 100  # Start ticket IDs from 100
    
if "vectors" not in st.session_state:
    st.session_state.vectors = None

# --- 2. RAG & AI Logic ---

@st.cache_resource
def initialize_rag():
    """
    Initializes the RAG system using local embeddings (no API quota).
    """
    try:
        # Use a small, fast local model
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Load Data - 50 rows is a good start for local CPU
        df = pd.read_csv("customer_support_tickets.csv", nrows=50)
        
        # Convert to LangChain Documents
        from langchain.docstore.document import Document
        docs = []
        for _, row in df.iterrows():
            content = f"""
            Ticket ID: {row.get('Ticket ID', 'N/A')}
            Type: {row.get('Ticket Type', 'N/A')}
            Subject: {row.get('Ticket Subject', 'N/A')}
            Description: {row.get('Ticket Description', '')}
            Resolution: {row.get('Resolution', 'No resolution provided')}
            """
            docs.append(Document(page_content=content, metadata={"source": "customer_support_tickets.csv"}))
        
        # Semantic Chunking / Splitting
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        final_docs = text_splitter.split_documents(docs)
        
        # Build Vector Store
        vector_store = FAISS.from_documents(final_docs, embeddings)
        return vector_store
    except Exception as e:
        st.error(f"Error initializing RAG: {e}")
        return None

def analyze_ticket_with_rag(text, vector_store, api_key):
    """
    Uses Gemini + RAG to analyze the ticket and provide a Draft Response.
    """
    if not api_key:
        return {
            "category": "General",
            "urgency": 50,
            "reasoning": "No API Key provided.",
            "draft_response": "Please configure the Gemini API Key to enable AI features."
        }

    llm = ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.3, google_api_key=api_key)
    
    # Retrieve Context
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    docs = retriever.get_relevant_documents(text)
    context_text = "\n\n".join([doc.page_content for doc in docs])
    
    # Prompt Template
    template = """
    You are a Senior Customer Support AI Agent. Your goal is to analyze the incoming customer query and provide a helpful, professional response based on similar past tickets and your general knowledge.
    
    Context from past resolved tickets:
    {context}
    
    Customer Query: {query}
    
    Tasks:
    1. Categorize the issue (Billing, Technical, General, etc.).
    2. Assess Urgency Level:
        - "Critical": System down, security breach, data loss (e.g., "crash", "hacked", "stolen").
        - "High": Financial issues, urgent bugs (e.g., "refund", "charge", "broken feature").
        - "Medium": General bugs or functional questions.
        - "Low": Feature requests or general information.
    3. Explain your reasoning for the categorization and urgency.
    4. Draft a direct, helpful response to the customer. If a solution is found in the context, suggest it.
    
    Output Format (JSON):
    {{
        "category": "CategoryString",
        "urgency_level": "Critical|High|Medium|Low",
        "reasoning": "Explanation...",
        "draft_response": "Hello..."
    }}
    ONLY return VALID JSON.
    """
    
    prompt = PromptTemplate(input_variables=["context", "query"], template=template)
    chain = LLMChain(llm=llm, prompt=prompt)
    
    try:
        response = chain.run(context=context_text, query=text)
        # Cleaner logic to parse JSON if LLM adds wrappers
        import json
        response = response.replace("```json", "").replace("```", "").strip()
        return json.loads(response)
    except Exception as e:
        # Fallback if AI fails
        return {
            "category": "General",
            "urgency_level": "Medium",
            "reasoning": f"AI Parsing Error: {str(e)}",
            "draft_response": "Thank you for contacting support. An agent will assume responsibility shortly."
        }

def add_to_knowledge_base(query, answer, vector_store):
    """
    Self-learning: Adds the new resolved Q&A to the vector store.
    """
    from langchain.docstore.document import Document
    new_doc = Document(page_content=f"Ticket Subject: Resolved Query\nTicket Description: {query}\nResolution: {answer}", metadata={"source": "user_feedback"})
    vector_store.add_documents([new_doc])
    st.toast("Brain updated! Knowledge base expanded.", icon="🧠")


# --- 3. Sidebar: Configuration & Role ---
st.sidebar.title("🔧 Configuration")

# API Key Input
api_key = st.sidebar.text_input("💎 Gemini API Key", type="password", help="Enter your Google Gemini API key to enable AI features.")

if api_key:
    # Initialize RAG on app load (no key needed for local embeddings, but trigger on key entry or app load)
    # Actually, local embeddings don't need the key, so we can init anytime.
    pass

if st.session_state.vectors is None:
    with st.spinner("Initializing Local AI Knowledge Base... (Downloading model first time)"):
        st.session_state.vectors = initialize_rag()
        if st.session_state.vectors:
            st.sidebar.success("AI Knowledge Base Ready")
else:
    st.sidebar.warning("Please enter API Key to activate AI.")

st.sidebar.divider()
active_role = st.sidebar.radio("Select Role", ["Customer Mode", "Agent Command Center"])


# --- 4. View 1: Customer Portal ---
if active_role == "Customer Mode":
    st.title("🎧 Customer Support Portal")
    st.write("Welcome! How can we help you today?")
    
    # Chat Interface using session state to track current conversation flow
    if "current_steps" not in st.session_state:
        st.session_state.current_steps = "ask" # ask -> solution -> feedback
    if "current_query" not in st.session_state:
        st.session_state.current_query = ""
    if "current_solution" not in st.session_state:
        st.session_state.current_solution = ""

    if st.session_state.current_steps == "ask":
        with st.expander("📝 Submit a New Ticket / Ask a Question", expanded=True):
            customer_text = st.text_area("Describe your issue:", height=150, placeholder="E.g., I was charged twice for my subscription...")
            
            if st.button("Get Help", type="primary"):
                if customer_text.strip():
                    st.session_state.current_query = customer_text
                    
                    # RAG Analysis
                    if st.session_state.vectors and api_key:
                        with st.spinner("Searching knowledge base..."):
                            # The analyze function still needs API key for Gemini execution
                            analysis = analyze_ticket_with_rag(customer_text, st.session_state.vectors, api_key)
                            st.session_state.current_solution = analysis
                            st.session_state.current_steps = "solution"
                            st.rerun()
                    else:
                        if not api_key:
                             st.error("⚠️ AI Key Missing. Please enter API Key in sidebar.")
                        else:
                            st.error("AI Retrieval Failed. Creating standard ticket.")
                            
                        # Fallback to simple ticket creation logic if wanted, or just stop.
                        # For now, let's create a ticket without AI if key is missing/failed
                        new_ticket = {
                            "id": st.session_state.ticket_counter,
                            "customer_text": customer_text,
                            "status": "Open",
                            "timestamp": datetime.datetime.now().strftime("%H:%M"),
                            "analysis": {"category": "Pending", "urgency_level": "Medium", "reasoning": "Manual Ticket", "draft_response": ""}
                        }
                        st.session_state.tickets.append(new_ticket)
                        st.session_state.ticket_counter += 1
                        st.info("Ticket created manually.")
                        time.sleep(1)
                        st.rerun()

    elif st.session_state.current_steps == "solution":
        st.info(f"**Your Query:** {st.session_state.current_query}")
        
        analysis = st.session_state.current_solution
        st.markdown("### 🤖 Suggestion")
        st.write(analysis.get("draft_response", "No response generated."))
        
        st.markdown("---")
        st.write("**Did this solve your problem?**")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("✅ Yes, solved!", type="primary"):
                # Self Learning
                if st.session_state.vectors:
                    add_to_knowledge_base(st.session_state.current_query, analysis.get("draft_response", ""), st.session_state.vectors)
                st.balloons()
                st.success("Great! We've updated our system to help others with this issue.")
                time.sleep(2)
                st.session_state.current_steps = "ask"
                st.session_state.current_query = ""
                st.rerun()
                
        with c2:
            if st.button("❌ No, I need an agent"):
                # Escalate / Create Ticket
                new_ticket = {
                    "id": st.session_state.ticket_counter,
                    "customer_text": st.session_state.current_query,
                    "status": "Open",
                    "timestamp": datetime.datetime.now().strftime("%H:%M"),
                    "analysis": analysis
                }
                st.session_state.tickets.append(new_ticket)
                st.session_state.ticket_counter += 1
                
                st.warning(f"Ticket #{new_ticket['id']} created. An agent will join shortly.")
                st.session_state.current_steps = "ask"
                st.session_state.current_query = ""
                time.sleep(2)
                st.rerun()
                
    st.divider()
    st.subheader("Your Active Tickets")
    if not st.session_state.tickets:
        st.info("No active tickets.")
    else:
        for t in reversed(st.session_state.tickets):
            # Only showing basic info for customer
            with st.container(border=True):
                col1, col2 = st.columns([1, 4])
                with col1:
                    st.write(f"**#{t['id']}**")
                    if t['status'] == "Open":
                        st.status("In Progress", state="running")
                    elif t['status'] == "Resolved":
                        st.caption("✅ Resolved")
                    else:
                        st.caption(f"⚠️ {t['status']}")
                with col2:
                    st.write(t['customer_text'])


# --- 5. View 2: Agent Command Center ---
elif active_role == "Agent Command Center":
    st.title("🛡️ Agent Command Center")
    if not api_key:
        st.warning("⚠️ Please provide Gemini API Key in the sidebar to interpret tickets.")
    
    # -- Metrics --
    # Calculate stats
    open_tickets = [t for t in st.session_state.tickets if t['status'] == 'Open' or t['status'] == 'Escalated']
    resolved_count = len([t for t in st.session_state.tickets if t['status'] == 'Resolved'])
    savings = resolved_count * 500
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Open Tickets", len(open_tickets), delta=f"{len(open_tickets)} pending")
    m2.metric("Est. Cost Savings", f"₹{savings:,}", delta="Auto-Resolution")
    if st.session_state.vectors:
        m3.metric("AI Knowledge Base", "Online", delta="Top Retrieval")
    else:
        m3.metric("AI Knowledge Base", "Offline", delta_color="inverse")
    
    st.divider()
    
    if not open_tickets:
        st.info("🎉 No open tickets! Good job team.")
    else:
        # -- Ticket Feed & Selection --
        # Helper to format selectbox options
        ticket_options = {f"#{t['id']} - {t['analysis'].get('category', 'Unknown')} ({t['timestamp']})": t for t in open_tickets}
        selected_option = st.selectbox("Select Active Ticket:", list(ticket_options.keys()))
        
        if selected_option:
            current_ticket = ticket_options[selected_option]
            analysis = current_ticket['analysis']
            
            # -- AI Workstation --
            st.markdown(f"### 🎫 Working on Ticket #{current_ticket['id']}")
            
            # Layout: Left for Query+Analysis, Right for Response
            col_left, col_right = st.columns([1, 1], gap="medium")
            
            with col_left:
                st.success("🗣️ **Customer Query:**")
                st.info(f"_{current_ticket['customer_text']}_")
                
                st.markdown("---")
                
                st.subheader("🤖 AI Analysis (Gemini + RAG)")
                
                # Urgency & Category Visuals
                uc1, uc2 = st.columns(2)
                
                urgency = analysis.get('urgency_level', 'Medium')
                color_map = {"Critical": "red", "High": "orange", "Medium": "blue", "Low": "green"}
                
                uc1.markdown(f"**Urgency Level:**\n\n:{color_map.get(urgency, 'blue')}[{urgency}]")
                uc2.metric("Category", analysis.get('category', 'General'))
                
                # Warning for critical
                if urgency == "Critical":
                    st.error("🚨 CRITICAL ISSUE: Immediate attention required!")

                # Reasoning Expander
                with st.expander("🧠 View Logic Reasoning"):
                    st.write(analysis.get('reasoning', 'No reasoning provided.'))
                    
            with col_right:
                st.subheader("✍️ Draft Response")
                
                # Editable Draft
                # We use a key based on ticket ID so the text area updates when ticket changes
                response_key = f"response_{current_ticket['id']}"
                draft_text = st.text_area(
                    "AI Suggested Reply (Editable):", 
                    value=analysis.get('draft_response', ''), 
                    height=300,
                    key=response_key
                )
                
                # Action Buttons
                b1, b2 = st.columns([1, 1])
                
                with b1:
                    if st.button("🚀 Send Response", type="primary", use_container_width=True):
                        # Update status
                        # Find the index in the original list to update it
                        for t in st.session_state.tickets:
                            if t['id'] == current_ticket['id']:
                                t['status'] = 'Resolved'
                                t['final_response'] = draft_text
                                break
                        
                        # Add approved response to knowledge base
                        if st.session_state.vectors:
                            add_to_knowledge_base(current_ticket['customer_text'], draft_text, st.session_state.vectors)
                            
                        st.balloons()
                        st.success("Response sent & Ticket Resolved!")
                        time.sleep(1)
                        st.rerun()
                        
                with b2:
                    if st.button("⚠️ Escalate", type="secondary", use_container_width=True):
                        for t in st.session_state.tickets:
                            if t['id'] == current_ticket['id']:
                                t['status'] = 'Escalated'
                                break
                        st.toast("Ticket escalated to Tier 2 Support.", icon="⚠️")
                        time.sleep(1)
                        st.rerun()
