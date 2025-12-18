import streamlit as st
from odoo_client import OdooClient
import time

# --- Configuration ---
ODOO_URL = "https://notebookcraft.odoo.com"
DB = "notebookcraft"
USERNAME = "bouazizimedali50@gmaim.com"
PASSWORD = "26fbf20b504cbc9db0191e127210aca3bea96d74"

# --- Page Config ---
st.set_page_config(page_title="NotebookCraft Chatbot", page_icon="📓")
st.title("📓 NotebookCraft Assistant")

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Initial greeting
    st.session_state.messages.append({"role": "assistant", "content": "Hello! I'm connected to your NotebookCraft Odoo system. ask me about products, stock, or manufacturing orders."})

if "odoo_client" not in st.session_state:
    with st.spinner("Connecting to Odoo..."):
        client = OdooClient(ODOO_URL, DB, USERNAME, PASSWORD)
        if client.authenticate():
            st.session_state.odoo_client = client
            st.success("Connected to Odoo!")
            time.sleep(1) # Show success message briefly
            st.rerun()
        else:
            st.error("Failed to connect to Odoo. Please check credentials in app.py")
            st.stop()

# --- Chat Logic ---
def process_query(query):
    client = st.session_state.odoo_client
    query = query.lower()

    if "product" in query or "list" in query:
        products = client.get_products()
        if not products:
             return "No products found."
        response = "Here are your products:\n\n"
        for p in products:
            response += f"- **{p['name']}**: {p['qty_available']} units available (${p['list_price']})\n"
        return response

    elif "manufacturing" in query or "order" in query:
        orders = client.get_manufacturing_orders()
        if not orders:
            return "No recent manufacturing orders found."
        response = "Recent Manufacturing Orders:\n\n"
        for o in orders:
             # Handle product_id being a list [id, name]
            p_name = o['product_id'][1] if isinstance(o['product_id'], list) else o['product_id']
            response += f"- **{o['name']}**: {p_name} ({o['qty_producing']} units) - Status: {o['state']}\n"
        return response
    
    elif "stock" in query:
        # Try to extract a potential product name? 
        # Simple fallback: list everything or ask for specific
        # For this demo, let's just show top products
        products = client.get_products(limit=5)
        response = "Current Stock Levels (Top 5):\n"
        for p in products:
             response += f"- {p['name']}: {p['qty_available']}\n"
        return response

    else:
        return "I can help you with:\n- Listing products\n- Checking stock\n- Viewing manufacturing orders\n\nTry asking 'Show me products' or 'List manufacturing orders'."

# --- UI ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("What would you like to know?"):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        with st.spinner("Checking Odoo..."):
            response = process_query(prompt)
            st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
