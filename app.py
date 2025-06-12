from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from mockinterview import UPSCInterviewSimulator
import tempfile
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize interview simulator
simulator = UPSCInterviewSimulator()

# In-memory storage for study plans (replace with database in production)
study_plans = {}

# Interview Endpoints
@app.route('/start-interview', methods=['POST'])
def start_interview():
    try:
        data = request.get_json()
        interview_type = data.get('interview_type', 'upsc')
        
        # Reset simulator for new session
        simulator.__init__()
        
        # Generate a session ID (in production, use a proper session management system)
        session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "message": f"{interview_type.upper()} interview session started"
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/next-question', methods=['POST'])
def next_question():
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({"error": "Session ID required"}), 400
            
        question = simulator.get_unique_question()
        return jsonify({
            "status": "success",
            "question": question,
            "session_id": session_id
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/evaluate', methods=['POST'])
def evaluate():
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        question = data.get('question')
        response = data.get('response')
        
        if not all([session_id, question, response]):
            return jsonify({"error": "Missing required fields"}), 400
            
        evaluation = simulator.evaluate_response(question, response)
        
        return jsonify({
            "status": "success",
            "evaluation": evaluation,
            "session_id": session_id
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/generate-report', methods=['POST'])
def generate_report():
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({"error": "Session ID required"}), 400
        
        # Create a temporary file for the report
        _, report_path = tempfile.mkstemp(suffix='.pdf')
        
        # Generate report
        simulator.generate_report(report_path)
        
        # Send the file as attachment
        return send_file(
            report_path,
            as_attachment=True,
            download_name=f"upsc_interview_report_{session_id}.pdf",
            mimetype='application/pdf'
        )
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
    finally:
        # Clean up the temporary file
        if os.path.exists(report_path):
            os.remove(report_path)

# Study Planner Endpoints
@app.route('/save-study-plan', methods=['POST'])
def save_study_plan():
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'default')  # In production, use actual user auth
        tasks = data.get('tasks', [])
        
        # Store in memory (replace with database in production)
        study_plans[user_id] = {
            "last_updated": datetime.now().isoformat(),
            "tasks": tasks
        }
        
        return jsonify({
            "status": "success",
            "saved_at": study_plans[user_id]["last_updated"],
            "task_count": len(tasks)
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/get-study-plan', methods=['GET'])
def get_study_plan():
    try:
        user_id = request.args.get('user_id', 'default')  # In production, use actual user auth
        
        # Retrieve from memory (replace with database in production)
        plan = study_plans.get(user_id, {
            "last_updated": None,
            "tasks": []
        })
        
        return jsonify({
            "status": "success",
            "plan": plan
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# Health Check
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "interview_simulator": "active",
            "study_planner": "active"
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)