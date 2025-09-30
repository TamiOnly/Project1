"""
交互助手模块
与学生进行交互，帮助解决实验中的问题
"""

import re
import jieba
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

class InteractiveAssistant:
    def __init__(self):
        """初始化交互助手"""
        # 问题分类关键词
        self.question_categories = {
            '实验原理': ['原理', '为什么', '机制', '理论', '依据'],
            '操作步骤': ['怎么做', '如何', '步骤', '操作', '方法'],
            '器材使用': ['器材', '设备', '仪器', '工具', '使用方法'],
            '数据处理': ['数据', '计算', '处理', '分析', '结果'],
            '故障排除': ['不工作', '失败', '错误', '问题', '故障'],
            '安全问题': ['安全', '危险', '防护', '注意事项'],
            '改进建议': ['改进', '优化', '提高', '建议', '完善']
        }
        
        # 常见问题和回答模板
        self.common_qa = {
            '实验原理': {
                '物理': [
                    "物理实验的核心是验证物理定律和测量物理量。",
                    "请确保理解实验背后的物理原理，这有助于分析实验现象。",
                    "建议先复习相关的物理理论知识。"
                ],
                '化学': [
                    "化学实验要注意反应条件和化学计量关系。",
                    "理解反应机理有助于预测和解释实验现象。",
                    "注意观察反应过程中的颜色、气味、温度等变化。"
                ],
                '生物': [
                    "生物实验需要严格控制环境条件。",
                    "理解生物过程的机制对实验设计很重要。",
                    "注意生物材料的活性和保存条件。"
                ]
            },
            '操作步骤': [
                "请按照实验步骤逐一进行，不要跳跃。",
                "每个步骤完成后，记录观察到的现象。",
                "如果某个步骤不清楚，可以先查阅相关资料。"
            ],
            '器材使用': [
                "使用前请检查器材是否完好。",
                "按照器材说明书正确操作。",
                "使用完毕后及时清洁和归位。"
            ],
            '数据处理': [
                "记录数据时要注意有效数字。",
                "重复测量可以减少随机误差。",
                "计算时要考虑误差传递。"
            ],
            '安全问题': [
                "实验前要了解所有安全注意事项。",
                "穿戴合适的防护用品。",
                "遇到紧急情况要立即停止实验并寻求帮助。"
            ]
        }
        
        # 实验故障诊断知识库
        self.troubleshooting = {
            '测量不准确': [
                "检查仪器是否校准",
                "确认测量方法是否正确",
                "检查环境因素影响",
                "重复测量取平均值"
            ],
            '反应不进行': [
                "检查反应条件（温度、压力、浓度）",
                "确认试剂是否过期或变质",
                "检查催化剂是否有效",
                "调整反应时间"
            ],
            '数据异常': [
                "检查实验操作是否规范",
                "排除系统误差",
                "检查数据记录是否有误",
                "分析异常数据的可能原因"
            ]
        }

    def process_message(self, message: str, context: Dict = None) -> Dict[str, Any]:
        """
        处理学生消息并生成回复
        
        Args:
            message: 学生的问题或消息
            context: 上下文信息（实验类型、当前阶段等）
            
        Returns:
            包含回复内容的字典
        """
        if context is None:
            context = {}
        
        # 分析问题类型
        question_type = self._classify_question(message)
        
        # 提取关键信息
        keywords = self._extract_keywords(message)
        
        # 生成回复
        response = self._generate_response(message, question_type, keywords, context)
        
        # 提供相关建议
        suggestions = self._get_related_suggestions(question_type, context)
        
        return {
            'response': response,
            'question_type': question_type,
            'suggestions': suggestions,
            'timestamp': datetime.now().isoformat()
        }

    def _classify_question(self, message: str) -> str:
        """分类学生的问题"""
        message_lower = message.lower()
        
        # 计算每个类别的匹配分数
        category_scores = {}
        for category, keywords in self.question_categories.items():
            score = sum(1 for keyword in keywords if keyword in message_lower)
            if score > 0:
                category_scores[category] = score
        
        # 返回得分最高的类别
        if category_scores:
            return max(category_scores, key=category_scores.get)
        else:
            return '一般问题'

    def _extract_keywords(self, message: str) -> List[str]:
        """提取消息中的关键词"""
        # 使用jieba分词
        words = jieba.lcut(message)
        
        # 过滤停用词和短词
        stop_words = {'的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        keywords = [word for word in words if len(word) > 1 and word not in stop_words]
        
        return keywords[:10]  # 返回前10个关键词

    def _generate_response(self, message: str, question_type: str, keywords: List[str], context: Dict) -> str:
        """生成回复内容"""
        subject_area = context.get('subject_area', '通用')
        
        # 检查是否是常见问题
        if self._is_common_question(message, question_type):
            return self._get_common_answer(question_type, subject_area)
        
        # 检查是否是故障问题
        troubleshooting_response = self._handle_troubleshooting(message, keywords)
        if troubleshooting_response:
            return troubleshooting_response
        
        # 生成个性化回复
        return self._generate_personalized_response(message, question_type, keywords, context)

    def _is_common_question(self, message: str, question_type: str) -> bool:
        """判断是否是常见问题"""
        common_patterns = {
            '实验原理': ['为什么', '原理是什么', '理论依据'],
            '操作步骤': ['怎么做', '如何操作', '步骤是什么'],
            '器材使用': ['怎么使用', '如何操作', '使用方法'],
            '数据处理': ['怎么计算', '如何分析', '数据处理'],
            '安全问题': ['安全吗', '注意什么', '危险吗']
        }
        
        if question_type in common_patterns:
            return any(pattern in message for pattern in common_patterns[question_type])
        
        return False

    def _get_common_answer(self, question_type: str, subject_area: str) -> str:
        """获取常见问题的回答"""
        if question_type in self.common_qa:
            if isinstance(self.common_qa[question_type], dict) and subject_area in self.common_qa[question_type]:
                answers = self.common_qa[question_type][subject_area]
            elif isinstance(self.common_qa[question_type], list):
                answers = self.common_qa[question_type]
            else:
                answers = ["我理解您的问题，让我为您提供一些建议。"]
            
            return " ".join(answers)
        
        return "这是一个很好的问题，让我为您详细解答。"

    def _handle_troubleshooting(self, message: str, keywords: List[str]) -> Optional[str]:
        """处理故障排除问题"""
        message_lower = message.lower()
        
        # 检查是否包含故障关键词
        fault_indicators = ['不工作', '失败', '错误', '问题', '故障', '不准确', '异常', '不正常']
        has_fault = any(indicator in message_lower for indicator in fault_indicators)
        
        if not has_fault:
            return None
        
        # 匹配具体的故障类型
        for fault_type, solutions in self.troubleshooting.items():
            if any(keyword in fault_type for keyword in keywords):
                response = f"针对'{fault_type}'问题，建议您尝试以下解决方案：\n"
                for i, solution in enumerate(solutions, 1):
                    response += f"{i}. {solution}\n"
                return response.strip()
        
        # 通用故障排除建议
        return ("遇到实验问题时，建议您：\n"
                "1. 仔细检查实验步骤是否正确\n"
                "2. 确认所有器材都正常工作\n"
                "3. 检查实验条件是否符合要求\n"
                "4. 如果问题持续，请寻求老师帮助")

    def _generate_personalized_response(self, message: str, question_type: str, keywords: List[str], context: Dict) -> str:
        """生成个性化回复"""
        response_templates = {
            '实验原理': "关于{keywords}的实验原理，我建议您从以下角度思考：首先理解相关的理论基础，然后分析实验现象与理论的对应关系。",
            '操作步骤': "对于{keywords}的操作，建议您按照标准流程进行，注意每个步骤的细节和安全要求。",
            '器材使用': "使用{keywords}时，请先熟悉其工作原理和操作方法，确保正确使用以获得准确结果。",
            '数据处理': "处理{keywords}相关的数据时，要注意数据的有效性和误差分析，建议使用适当的统计方法。",
            '故障排除': "针对{keywords}出现的问题，建议系统性地排查可能的原因，从最简单的因素开始检查。",
            '安全问题': "关于{keywords}的安全问题，请严格遵守实验室安全规范，做好个人防护。",
            '改进建议': "要改进{keywords}相关的实验，可以从实验设计、操作规范、数据处理等方面入手。"
        }
        
        template = response_templates.get(question_type, "关于您提到的{keywords}，我建议您仔细分析相关的理论和实践要点。")
        
        # 格式化关键词
        keywords_str = "、".join(keywords[:3]) if keywords else "相关内容"
        
        return template.format(keywords=keywords_str)

    def _get_related_suggestions(self, question_type: str, context: Dict) -> List[str]:
        """获取相关建议"""
        suggestions_map = {
            '实验原理': [
                "建议复习相关的理论知识",
                "可以查阅教材或参考资料",
                "尝试用自己的话解释实验原理"
            ],
            '操作步骤': [
                "仔细阅读实验指导书",
                "观看相关的操作视频",
                "请教有经验的同学或老师"
            ],
            '器材使用': [
                "查阅器材使用说明书",
                "在老师指导下练习操作",
                "注意器材的维护和保养"
            ],
            '数据处理': [
                "学习基本的数据分析方法",
                "使用合适的计算工具",
                "注意数据的有效数字"
            ],
            '故障排除': [
                "保持冷静，系统性排查",
                "记录问题现象和处理过程",
                "及时寻求帮助"
            ],
            '安全问题': [
                "熟悉实验室安全规则",
                "正确穿戴防护用品",
                "了解应急处理程序"
            ]
        }
        
        return suggestions_map.get(question_type, [
            "仔细思考问题的本质",
            "查阅相关资料",
            "与同学讨论交流"
        ])

    def get_improvement_suggestions(self, current_status: Dict) -> List[str]:
        """根据当前状态提供改进建议"""
        suggestions = []
        
        # 根据实验进度提供建议
        progress = current_status.get('progress', 0)
        if progress < 30:
            suggestions.append("建议先完善实验设计和准备工作")
        elif progress < 70:
            suggestions.append("注意实验过程中的数据记录和现象观察")
        else:
            suggestions.append("重点关注数据分析和结论总结")
        
        # 根据遇到的问题提供建议
        issues = current_status.get('issues', [])
        if issues:
            suggestions.append("针对遇到的问题，建议逐一分析解决")
        
        # 根据实验类型提供建议
        experiment_type = current_status.get('experiment_type', '')
        if '物理' in experiment_type:
            suggestions.append("注意测量精度和误差分析")
        elif '化学' in experiment_type:
            suggestions.append("注意反应条件和安全操作")
        elif '生物' in experiment_type:
            suggestions.append("注意样本处理和环境控制")
        
        return suggestions[:5]  # 返回最多5个建议