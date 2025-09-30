from flask import Flask, render_template, request, jsonify, session
import os
from dotenv import load_dotenv
import json
from datetime import datetime
import uuid

# 导入自定义模块
from modules.experiment_evaluator import ExperimentEvaluator
from modules.interactive_assistant import InteractiveAssistant
from modules.result_evaluator import ResultEvaluator

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-here')

# 初始化各个模块
experiment_evaluator = ExperimentEvaluator()
interactive_assistant = InteractiveAssistant()
result_evaluator = ResultEvaluator()

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/evaluate-experiment', methods=['POST'])
def evaluate_experiment():
    """评估实验方案可行性"""
    try:
        data = request.get_json()
        experiment_plan = data.get('experiment_plan', '')
        subject_area = data.get('subject_area', '物理')
        
        if not experiment_plan:
            return jsonify({'error': '请提供实验方案'}), 400
        
        # 使用实验评估模块
        evaluation = experiment_evaluator.evaluate_feasibility(experiment_plan, subject_area)
        
        # 保存评估记录
        session_id = session.get('session_id', str(uuid.uuid4()))
        session['session_id'] = session_id
        
        return jsonify({
            'success': True,
            'evaluation': evaluation,
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': f'评估过程中出现错误: {str(e)}'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """与学生进行交互对话"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        context = data.get('context', {})
        
        if not message:
            return jsonify({'error': '请提供消息内容'}), 400
        
        # 使用交互助手模块
        response = interactive_assistant.process_message(message, context)
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({'error': f'对话过程中出现错误: {str(e)}'}), 500

@app.route('/evaluate-result', methods=['POST'])
def evaluate_result():
    """评估实验结果"""
    try:
        data = request.get_json()
        experiment_data = data.get('experiment_data', {})
        original_plan = data.get('original_plan', '')
        
        if not experiment_data:
            return jsonify({'error': '请提供实验数据'}), 400
        
        # 使用结果评估模块
        evaluation = result_evaluator.evaluate_experiment_result(
            experiment_data, original_plan
        )
        
        return jsonify({
            'success': True,
            'evaluation': evaluation
        })
        
    except Exception as e:
        return jsonify({'error': f'结果评估过程中出现错误: {str(e)}'}), 500

@app.route('/get-suggestions', methods=['POST'])
def get_suggestions():
    """获取实验改进建议"""
    try:
        data = request.get_json()
        current_status = data.get('current_status', {})
        
        suggestions = interactive_assistant.get_improvement_suggestions(current_status)
        
        return jsonify({
            'success': True,
            'suggestions': suggestions
        })
        
    except Exception as e:
        return jsonify({'error': f'获取建议过程中出现错误: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)