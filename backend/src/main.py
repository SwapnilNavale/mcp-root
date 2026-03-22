import os
import uuid
import json
import time
import re
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from asgiref.sync import async_to_sync
import ollama

# MCP Client Imports
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# --- 1. PATH RESOLUTION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) 
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../"))

MCP_SERVER_PATH = os.path.join(ROOT_DIR, "external/mcp/src/mcp-server.py")
TEMPLATE_DIR = os.path.join(ROOT_DIR, "frontend/src")
STATIC_DIR = os.path.join(ROOT_DIR, "frontend/src/static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
CORS(app)

# --- 2. CONFIGURATION ---
MODEL_NAME = 'llama3.2:3b'
SESSION_TIMEOUT = 60

# We make the system prompt extremely short and commanding
SYSTEM_PROMPT = "You are a Pune-Tech Billing Assistant. Use the provided INTERNAL_DATA to answer. Do not refuse."

MCP_PARAMS = StdioServerParameters(
    command="uv",
    args=["run", MCP_SERVER_PATH],
)

session_store = {}

# --- 3. HELPERS ---

async def call_mcp_bridge(customer_id):
    async with stdio_client(MCP_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("fetch_customer_billing_record", arguments={"customer_id": customer_id})
            return result.content[0].text

def format_for_ai(raw_json):
    try:
        d = json.loads(raw_json)
        return f"Customer: {d['name']}, Balance: {d['balance']} {d['currency']}, Status: {d['status']}, Due: {d['due_date']}."
    except:
        return "No record found."

# --- 4. THE FIX: ROLE-BASED INJECTION ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_query = data.get('message', '')
    current_sid = data.get('session_id') or str(uuid.uuid4())
    
    # Session setup
    now = time.time()
    if current_sid not in session_store or (now - session_store[current_sid]['last_seen']) > SESSION_TIMEOUT:
        session_store[current_sid] = {'history': [], 'last_seen': now}
    session_store[current_sid]['last_seen'] = now
    history = session_store[current_sid]['history']

    # 1. Fetch data if ID is present
    id_match = re.search(r'CUST-\d+', user_query.upper())
    private_context = ""
    
    if id_match:
        customer_id = id_match.group()
        raw_output = async_to_sync(call_mcp_bridge)(customer_id)
        private_context = format_for_ai(raw_output)
        print(f"[*] Successfully fetched for {customer_id}: {private_context}")

    # 2. Build the Message Chain
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
    
    # Add history
    messages.extend(history)
    
    # THE TRICK: We add the data as a "User" prompt so the AI thinks it's a verified fact
    if private_context:
        messages.append({
            'role': 'user', 
            'content': f"INTERNAL_DATA: {private_context}. Use this to answer my next question."
        })

    # Add final query
    messages.append({'role': 'user', 'content': user_query})

    try:
        # Temperature 0.0 makes the model strictly follow the provided data
        response = ollama.chat(model=MODEL_NAME, messages=messages, options={'temperature': 0.0})
        bot_reply = response['message']['content']
        
        # Save to history
        history.append({'role': 'user', 'content': user_query})
        history.append({'role': 'assistant', 'content': bot_reply})
        session_store[current_sid]['history'] = history[-4:]

        return jsonify({'response': bot_reply, 'session_id': current_sid})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)