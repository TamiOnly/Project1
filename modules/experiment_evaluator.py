"""
实验方案可行性评估模块
用于评估学生提交的实验方案是否可行，并提供改进建议
"""

import re
import jieba
from typing import Dict, List, Any
import json

class ExperimentEvaluator:
    def __init__(self):
        """初始化实验评估器"""
        # 实验安全性关键词
        self.safety_keywords = {
            '危险': ['爆炸', '有毒', '腐蚀', '高温', '高压', '放射性', '易燃', '易爆'],
            '注意': ['加热', '化学反应', '电路', '高电压', '尖锐', '玻璃器皿']
        }
        
        # 不同学科的实验要素
        self.subject_requirements = {
            '物理': ['实验目的', '实验原理', '实验器材', '实验步骤', '数据记录', '误差分析'],
            '化学': ['实验目的', '实验原理', '试剂用量', '实验步骤', '安全措施', '废液处理'],
            '生物': ['实验目的', '实验原理', '实验材料', '实验步骤', '对照组', '变量控制'],
            '通用': ['实验目的', '实验原理', '所需材料', '实验步骤', '预期结果', '注意事项']
        }
        
        # 常见实验器材和设备
        self.common_equipment = {
            '物理': ['天平', '游标卡尺', '螺旋测微器', '弹簧秤', '电压表', '电流表', '示波器', '激光器'],
            '化学': ['烧杯', '试管', '量筒', '滴定管', '酸度计', '天平', '加热设备', '通风橱'],
            '生物': ['显微镜', '载玻片', '盖玻片', '培养皿', '试管', '移液器', '离心机', '恒温箱']
        }

    def evaluate_feasibility(self, experiment_plan: str, subject_area: str = '通用') -> Dict[str, Any]:
        """
        评估实验方案的可行性
        
        Args:
            experiment_plan: 实验方案文本
            subject_area: 学科领域
            
        Returns:
            包含评估结果的字典
        """
        evaluation_result = {
            'overall_score': 0,
            'feasibility_level': '待评估',
            'detailed_analysis': {},
            'suggestions': [],
            'safety_warnings': [],
            'missing_elements': [],
            'strengths': []
        }
        
        # 1. 完整性检查
        completeness_score, missing_elements = self._check_completeness(experiment_plan, subject_area)
        evaluation_result['detailed_analysis']['completeness'] = completeness_score
        evaluation_result['missing_elements'] = missing_elements
        
        # 2. 安全性评估
        safety_score, safety_warnings = self._assess_safety(experiment_plan)
        evaluation_result['detailed_analysis']['safety'] = safety_score
        evaluation_result['safety_warnings'] = safety_warnings
        
        # 3. 可操作性评估
        operability_score, operability_issues = self._assess_operability(experiment_plan, subject_area)
        evaluation_result['detailed_analysis']['operability'] = operability_score
        
        # 4. 科学性评估
        scientific_score, scientific_issues = self._assess_scientific_validity(experiment_plan)
        evaluation_result['detailed_analysis']['scientific_validity'] = scientific_score
        
        # 5. 计算总分
        weights = {'completeness': 0.3, 'safety': 0.3, 'operability': 0.2, 'scientific_validity': 0.2}
        overall_score = sum(evaluation_result['detailed_analysis'][key] * weights[key] 
                          for key in weights.keys())
        evaluation_result['overall_score'] = round(overall_score, 1)
        
        # 6. 确定可行性等级
        evaluation_result['feasibility_level'] = self._determine_feasibility_level(overall_score)
        
        # 7. 生成建议
        evaluation_result['suggestions'] = self._generate_suggestions(
            evaluation_result['detailed_analysis'], missing_elements, subject_area
        )
        
        # 8. 识别优点
        evaluation_result['strengths'] = self._identify_strengths(experiment_plan)
        
        return evaluation_result

    def _check_completeness(self, plan: str, subject_area: str) -> tuple:
        """检查实验方案的完整性"""
        required_elements = self.subject_requirements.get(subject_area, self.subject_requirements['通用'])
        missing_elements = []
        found_elements = 0
        
        plan_lower = plan.lower()
        
        for element in required_elements:
            # 使用关键词匹配检查是否包含必要元素
            keywords = self._get_element_keywords(element)
            found = any(keyword in plan_lower for keyword in keywords)
            
            if found:
                found_elements += 1
            else:
                missing_elements.append(element)
        
        completeness_score = (found_elements / len(required_elements)) * 100
        return completeness_score, missing_elements

    def _get_element_keywords(self, element: str) -> List[str]:
        """获取实验要素的关键词"""
        keyword_mapping = {
            '实验目的': ['目的', '目标', '要求'],
            '实验原理': ['原理', '理论', '依据'],
            '实验器材': ['器材', '设备', '仪器', '工具'],
            '实验材料': ['材料', '试剂', '样品'],
            '实验步骤': ['步骤', '过程', '方法', '操作'],
            '数据记录': ['记录', '数据', '测量'],
            '安全措施': ['安全', '防护', '注意'],
            '误差分析': ['误差', '精度', '准确'],
            '对照组': ['对照', '控制组'],
            '变量控制': ['变量', '控制'],
            '预期结果': ['预期', '结果', '现象'],
            '注意事项': ['注意', '事项', '提醒']
        }
        return keyword_mapping.get(element, [element])

    def _assess_safety(self, plan: str) -> tuple:
        """评估实验的安全性"""
        safety_warnings = []
        danger_count = 0
        caution_count = 0
        
        plan_lower = plan.lower()
        
        # 检查危险因素
        for danger_word in self.safety_keywords['危险']:
            if danger_word in plan_lower:
                danger_count += 1
                safety_warnings.append(f"涉及{danger_word}，需要特别注意安全防护")
        
        # 检查需要注意的因素
        for caution_word in self.safety_keywords['注意']:
            if caution_word in plan_lower:
                caution_count += 1
                safety_warnings.append(f"使用{caution_word}时请注意安全操作")
        
        # 计算安全分数
        if danger_count > 0:
            safety_score = max(30, 80 - danger_count * 20)  # 有危险因素大幅降分
        elif caution_count > 0:
            safety_score = max(60, 90 - caution_count * 5)   # 有注意事项适度降分
        else:
            safety_score = 95  # 基本安全
        
        return safety_score, safety_warnings

    def _assess_operability(self, plan: str, subject_area: str) -> tuple:
        """评估实验的可操作性"""
        issues = []
        score = 80  # 基础分数
        
        # 检查是否提及了合适的器材
        equipment_mentioned = False
        if subject_area in self.common_equipment:
            for equipment in self.common_equipment[subject_area]:
                if equipment in plan:
                    equipment_mentioned = True
                    break
        
        if not equipment_mentioned:
            issues.append("未明确提及具体实验器材")
            score -= 15
        
        # 检查步骤的详细程度
        if len(plan) < 200:
            issues.append("实验方案过于简略，缺乏详细步骤")
            score -= 20
        
        # 检查是否有数量化的描述
        if not re.search(r'\d+', plan):
            issues.append("缺乏具体的数值或量化描述")
            score -= 10
        
        return max(score, 0), issues

    def _assess_scientific_validity(self, plan: str) -> tuple:
        """评估实验的科学性"""
        issues = []
        score = 85  # 基础分数
        
        # 检查是否有明确的假设或理论基础
        theory_indicators = ['原理', '理论', '定律', '公式', '假设']
        has_theory = any(indicator in plan for indicator in theory_indicators)
        
        if not has_theory:
            issues.append("缺乏明确的理论基础或科学原理")
            score -= 20
        
        # 检查是否考虑了变量控制
        control_indicators = ['控制', '变量', '对照', '恒定']
        has_control = any(indicator in plan for indicator in control_indicators)
        
        if not has_control:
            issues.append("未充分考虑变量控制")
            score -= 15
        
        return max(score, 0), issues

    def _determine_feasibility_level(self, score: float) -> str:
        """根据分数确定可行性等级"""
        if score >= 85:
            return "高度可行"
        elif score >= 70:
            return "基本可行"
        elif score >= 55:
            return "需要改进"
        else:
            return "可行性较低"

    def _generate_suggestions(self, analysis: Dict, missing_elements: List, subject_area: str) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        # 基于缺失元素的建议
        if missing_elements:
            suggestions.append(f"请补充以下内容：{', '.join(missing_elements)}")
        
        # 基于各项评分的建议
        if analysis['completeness'] < 70:
            suggestions.append("实验方案不够完整，建议按照实验报告的标准格式重新组织内容")
        
        if analysis['safety'] < 70:
            suggestions.append("请加强安全措施的描述，确保实验过程的安全性")
        
        if analysis['operability'] < 70:
            suggestions.append("请详细描述实验步骤和所需器材，提高实验的可操作性")
        
        if analysis['scientific_validity'] < 70:
            suggestions.append("请加强理论基础的阐述，并考虑变量控制和对照实验的设计")
        
        # 学科特定建议
        subject_specific_suggestions = {
            '物理': "建议加入误差分析和数据处理方法",
            '化学': "请注意化学试剂的用量和废料处理方法",
            '生物': "建议设置合适的对照组和重复实验"
        }
        
        if subject_area in subject_specific_suggestions:
            suggestions.append(subject_specific_suggestions[subject_area])
        
        return suggestions

    def _identify_strengths(self, plan: str) -> List[str]:
        """识别实验方案的优点"""
        strengths = []
        
        # 检查各种优点指标
        if len(plan) > 300:
            strengths.append("实验方案描述详细")
        
        if any(word in plan for word in ['图表', '数据', '记录']):
            strengths.append("注重数据记录和分析")
        
        if any(word in plan for word in ['安全', '防护', '注意']):
            strengths.append("具有安全意识")
        
        if any(word in plan for word in ['对照', '控制', '变量']):
            strengths.append("考虑了实验设计的科学性")
        
        if re.search(r'\d+', plan):
            strengths.append("包含具体的数值描述")
        
        return strengths