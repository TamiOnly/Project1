// 全局变量
let currentSection = 'home';
let chatHistory = [];

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    showSection('home');
});

// 显示指定区域
function showSection(sectionName) {
    // 隐藏所有内容区域
    const sections = document.querySelectorAll('.content-section');
    sections.forEach(section => {
        section.style.display = 'none';
    });
    
    // 显示或隐藏功能卡片
    const featureCards = document.querySelector('.feature-cards');
    if (sectionName === 'home') {
        featureCards.style.display = 'grid';
        currentSection = 'home';
    } else {
        featureCards.style.display = 'none';
        const targetSection = document.getElementById(sectionName);
        if (targetSection) {
            targetSection.style.display = 'block';
            currentSection = sectionName;
            
            // 添加动画效果
            targetSection.classList.add('animate__animated', 'animate__fadeInUp');
        }
    }
}

// 评估实验方案
async function evaluateExperiment() {
    const experimentPlan = document.getElementById('experiment-plan').value.trim();
    const subjectArea = document.getElementById('subject-select').value;
    
    if (!experimentPlan) {
        showNotification('请输入实验方案', 'warning');
        return;
    }
    
    // 显示加载状态
    showLoading(true);
    const spinner = document.getElementById('evaluate-spinner');
    const button = spinner.parentElement;
    spinner.style.display = 'inline-block';
    button.disabled = true;
    
    try {
        const response = await fetch('/evaluate-experiment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                experiment_plan: experimentPlan,
                subject_area: subjectArea
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayEvaluationResult(result.evaluation);
        } else {
            showNotification(result.error || '评估失败', 'error');
        }
    } catch (error) {
        console.error('评估错误:', error);
        showNotification('网络错误，请检查连接', 'error');
    } finally {
        showLoading(false);
        spinner.style.display = 'none';
        button.disabled = false;
    }
}

// 显示评估结果
function displayEvaluationResult(evaluation) {
    const resultContainer = document.getElementById('evaluation-result');
    
    // 确定分数颜色类别
    const scoreClass = getScoreClass(evaluation.overall_score);
    const gradeClass = `grade-${evaluation.feasibility_level === '高度可行' ? 'a' : 
                              evaluation.feasibility_level === '基本可行' ? 'b' : 
                              evaluation.feasibility_level === '需要改进' ? 'c' : 'd'}`;
    
    const html = `
        <div class="result-header">
            <i class="fas fa-chart-bar"></i>
            <h3>评估结果</h3>
        </div>
        
        <div class="score-display">
            <div class="score-circle ${scoreClass}">
                ${evaluation.overall_score}分
            </div>
            <div class="grade-badge ${gradeClass}">
                ${evaluation.feasibility_level}
            </div>
        </div>
        
        <div class="detailed-scores">
            <h4><i class="fas fa-list-ul"></i> 详细评分</h4>
            <div class="score-breakdown">
                <div class="score-item">
                    <span>完整性：</span>
                    <span class="score">${evaluation.detailed_analysis.completeness?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>安全性：</span>
                    <span class="score">${evaluation.detailed_analysis.safety?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>可操作性：</span>
                    <span class="score">${evaluation.detailed_analysis.operability?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>科学性：</span>
                    <span class="score">${evaluation.detailed_analysis.scientific_validity?.toFixed(1) || 0}分</span>
                </div>
            </div>
        </div>
        
        ${evaluation.strengths && evaluation.strengths.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-thumbs-up"></i> 优点</h4>
            <ul class="result-list strengths">
                ${evaluation.strengths.map(strength => `<li>${strength}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.missing_elements && evaluation.missing_elements.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-exclamation-triangle"></i> 缺失要素</h4>
            <ul class="result-list weaknesses">
                ${evaluation.missing_elements.map(element => `<li>${element}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.safety_warnings && evaluation.safety_warnings.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-shield-alt"></i> 安全提醒</h4>
            <ul class="result-list weaknesses">
                ${evaluation.safety_warnings.map(warning => `<li>${warning}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.suggestions && evaluation.suggestions.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-lightbulb"></i> 改进建议</h4>
            <ul class="result-list suggestions">
                ${evaluation.suggestions.map(suggestion => `<li>${suggestion}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
    `;
    
    resultContainer.innerHTML = html;
    resultContainer.style.display = 'block';
    
    // 滚动到结果区域
    resultContainer.scrollIntoView({ behavior: 'smooth' });
}

// 发送聊天消息
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    // 添加用户消息到聊天界面
    addMessageToChat(message, 'user');
    input.value = '';
    
    // 显示加载状态
    const loadingMessage = addMessageToChat('正在思考中...', 'bot', true);
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                context: {
                    subject_area: document.getElementById('subject-select')?.value || '通用'
                }
            })
        });
        
        const result = await response.json();
        
        // 移除加载消息
        loadingMessage.remove();
        
        if (result.success) {
            addMessageToChat(result.response.response, 'bot');
            
            // 如果有建议，也显示出来
            if (result.response.suggestions && result.response.suggestions.length > 0) {
                const suggestionsText = "相关建议：\n" + result.response.suggestions.join("\n");
                setTimeout(() => addMessageToChat(suggestionsText, 'bot'), 500);
            }
        } else {
            addMessageToChat('抱歉，我现在无法回答您的问题。请稍后再试。', 'bot');
        }
    } catch (error) {
        console.error('聊天错误:', error);
        loadingMessage.remove();
        addMessageToChat('网络连接出现问题，请检查网络后重试。', 'bot');
    }
}

// 添加消息到聊天界面
function addMessageToChat(message, sender, isLoading = false) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const icon = sender === 'bot' ? 'fa-robot' : 'fa-user';
    
    messageDiv.innerHTML = `
        <div class="message-content">
            <i class="fas ${icon}"></i>
            <div class="text ${isLoading ? 'loading' : ''}">${message}</div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv;
}

// 处理聊天输入框回车事件
function handleChatKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// 评估实验结果
async function evaluateResult() {
    const originalPlan = document.getElementById('original-plan').value.trim();
    const experimentData = document.getElementById('experiment-data').value.trim();
    const conclusion = document.getElementById('conclusion').value.trim();
    
    if (!experimentData) {
        showNotification('请输入实验数据和结果', 'warning');
        return;
    }
    
    // 构造实验数据对象
    const experimentDataObj = {
        measurements: parseExperimentData(experimentData),
        conclusion: conclusion,
        analysis_method: experimentData.includes('分析') ? experimentData : '',
        charts: experimentData.includes('图') || experimentData.includes('表') ? ['图表'] : [],
        statistical_analysis: parseStatisticalData(experimentData),
        structure: { well_organized: experimentData.length > 200 },
        formatting: { 
            units_consistent: experimentData.includes('单位'),
            significant_figures: /\d+\.\d+/.test(experimentData)
        }
    };
    
    // 显示加载状态
    showLoading(true);
    const spinner = document.getElementById('result-spinner');
    const button = spinner.parentElement;
    spinner.style.display = 'inline-block';
    button.disabled = true;
    
    try {
        const response = await fetch('/evaluate-result', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                experiment_data: experimentDataObj,
                original_plan: originalPlan
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayResultEvaluation(result.evaluation);
        } else {
            showNotification(result.error || '评估失败', 'error');
        }
    } catch (error) {
        console.error('评估错误:', error);
        showNotification('网络错误，请检查连接', 'error');
    } finally {
        showLoading(false);
        spinner.style.display = 'none';
        button.disabled = false;
    }
}

// 显示结果评估
function displayResultEvaluation(evaluation) {
    const resultContainer = document.getElementById('result-evaluation');
    
    const scoreClass = getScoreClass(evaluation.overall_score);
    const gradeClass = `grade-${evaluation.grade_level.toLowerCase()}`;
    
    const html = `
        <div class="result-header">
            <i class="fas fa-award"></i>
            <h3>实验结果评价</h3>
        </div>
        
        <div class="score-display">
            <div class="score-circle ${scoreClass}">
                ${evaluation.overall_score}分
            </div>
            <div class="grade-badge ${gradeClass}">
                等级 ${evaluation.grade_level}
            </div>
        </div>
        
        <div class="detailed-scores">
            <h4><i class="fas fa-chart-pie"></i> 各维度评分</h4>
            <div class="score-breakdown">
                <div class="score-item">
                    <span>数据质量：</span>
                    <span class="score">${evaluation.detailed_scores.data_quality?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>分析方法：</span>
                    <span class="score">${evaluation.detailed_scores.analysis_method?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>结论有效性：</span>
                    <span class="score">${evaluation.detailed_scores.conclusion_validity?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>展示质量：</span>
                    <span class="score">${evaluation.detailed_scores.presentation?.toFixed(1) || 0}分</span>
                </div>
                <div class="score-item">
                    <span>创新性：</span>
                    <span class="score">${evaluation.detailed_scores.innovation?.toFixed(1) || 0}分</span>
                </div>
            </div>
        </div>
        
        ${evaluation.evaluation_summary ? `
        <div class="result-section">
            <h4><i class="fas fa-file-alt"></i> 评估总结</h4>
            <div class="summary-text">
                ${evaluation.evaluation_summary.replace(/\n/g, '<br>')}
            </div>
        </div>
        ` : ''}
        
        ${evaluation.strengths && evaluation.strengths.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-star"></i> 优点</h4>
            <ul class="result-list strengths">
                ${evaluation.strengths.map(strength => `<li>${strength}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.weaknesses && evaluation.weaknesses.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-exclamation-circle"></i> 不足之处</h4>
            <ul class="result-list weaknesses">
                ${evaluation.weaknesses.map(weakness => `<li>${weakness}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.suggestions && evaluation.suggestions.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-arrow-up"></i> 改进建议</h4>
            <ul class="result-list suggestions">
                ${evaluation.suggestions.map(suggestion => `<li>${suggestion}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
        
        ${evaluation.improvement_areas && evaluation.improvement_areas.length > 0 ? `
        <div class="result-section">
            <h4><i class="fas fa-target"></i> 重点改进领域</h4>
            <ul class="result-list">
                ${evaluation.improvement_areas.map(area => `<li>${area}</li>`).join('')}
            </ul>
        </div>
        ` : ''}
    `;
    
    resultContainer.innerHTML = html;
    resultContainer.style.display = 'block';
    
    // 滚动到结果区域
    resultContainer.scrollIntoView({ behavior: 'smooth' });
}

// 工具函数

// 根据分数获取样式类
function getScoreClass(score) {
    if (score >= 85) return 'score-excellent';
    if (score >= 70) return 'score-good';
    if (score >= 60) return 'score-fair';
    return 'score-poor';
}

// 显示加载状态
function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    overlay.style.display = show ? 'flex' : 'none';
}

// 显示通知
function showNotification(message, type = 'info') {
    // 创建通知元素
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas ${type === 'error' ? 'fa-exclamation-circle' : 
                        type === 'warning' ? 'fa-exclamation-triangle' : 
                        type === 'success' ? 'fa-check-circle' : 'fa-info-circle'}"></i>
        <span>${message}</span>
    `;
    
    // 添加样式
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 10px;
        color: white;
        font-weight: 500;
        z-index: 10000;
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 300px;
        animation: slideInRight 0.3s ease;
        background: ${type === 'error' ? '#f56565' : 
                    type === 'warning' ? '#ed8936' : 
                    type === 'success' ? '#48bb78' : '#4299e1'};
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    `;
    
    document.body.appendChild(notification);
    
    // 3秒后自动移除
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// 解析实验数据
function parseExperimentData(dataText) {
    const numbers = dataText.match(/\d+\.?\d*/g);
    return numbers ? numbers.map(n => parseFloat(n)).slice(0, 10) : [];
}

// 解析统计数据
function parseStatisticalData(dataText) {
    const stats = {};
    
    if (dataText.includes('平均') || dataText.includes('均值')) {
        stats.mean = true;
    }
    
    if (dataText.includes('标准差') || dataText.includes('偏差')) {
        stats.std_deviation = true;
    }
    
    if (dataText.includes('误差') || dataText.includes('精度')) {
        stats.error_analysis = true;
    }
    
    return stats;
}

// 添加CSS动画
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    .score-breakdown {
        display: grid;
        gap: 10px;
        margin-top: 15px;
    }
    
    .score-item {
        display: flex;
        justify-content: space-between;
        padding: 10px 15px;
        background: white;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    
    .score-item .score {
        font-weight: bold;
        color: #667eea;
    }
    
    .summary-text {
        background: white;
        padding: 20px;
        border-radius: 10px;
        line-height: 1.8;
        color: #4a5568;
    }
`;
document.head.appendChild(style);