from flask import Flask, render_template, request, jsonify
import json
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add agents directory to path so we can import the module
sys.path.append(os.path.join(os.path.dirname(__file__), 'agents'))
from evidence_collector import run_evidence_collection_process

app = Flask(__name__)

INPUT_DIR = os.path.join(os.path.dirname(__file__), "Input")

@app.route('/')
def home():
    # Load default input to show in the UI
    default_input = {}
    default_profile = {}
    try:
        with open(os.path.join(INPUT_DIR, 'classification_output_01.json'), 'r') as f:
            default_input = json.load(f)
        with open(os.path.join(INPUT_DIR, 'customer_profile_sample_01.json'), 'r') as f:
            default_profile = json.load(f)
    except Exception as e:
        print(f"Error loading default input: {e}")
    
    return render_template('index.html', 
                           default_input=json.dumps(default_input, indent=2),
                           default_profile=json.dumps(default_profile, indent=2))

@app.route('/run_agent', methods=['POST'])
def run_agent():
    try:
        data = request.json
        complaint_data = data.get('complaint')
        profile_data = data.get('customer_profile')
        
        if not complaint_data or not profile_data:
            return jsonify({"status": "error", "message": "Both complaint and customer profile are required."}), 400
        
        # Run the agent
        history = run_evidence_collection_process(complaint_data, profile_data)
        
        # Simple heuristic to get the last message content which should be the JSON
        last_message = history[-1]['content']
        
        return jsonify({
            "status": "success",
            "result": last_message,
            "full_history": history
        })
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
