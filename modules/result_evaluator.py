"""
实验结果评估模块
通过实验结果对学生进行评价
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import json
import re
from datetime import datetime

class ResultEvaluator:
    def __init__(self):
        """初始化结果评估器"""
        # 评估维度和权重
        self.evaluation_dimensions = {
            'data_quality': 0.25,      # 数据质量
            'analysis_method': 0.20,   # 分析方法
            'conclusion_validity': 0.25, # 结论有效性
            'presentation': 0.15,      # 展示质量
            'innovation': 0.15         # 创新性
        }
        
        # 评分标准
        self.scoring_criteria = {
            'data_quality': {
                'excellent': (90, 100, "数据完整、准确，测量精度高"),
                'good': (80, 89, "数据基本完整，准确性较好"),
                'fair': (70, 79, "数据有一定缺失或误差"),
                'poor': (0, 69, "数据质量差，存在明显问题")
            },
            'analysis_method': {
                'excellent': (90, 100, "分析方法科学合理，逻辑清晰"),
                'good': (80, 89, "分析方法基本正确，有一定逻辑"),
                'fair': (70, 79, "分析方法简单，逻辑一般"),
                'poor': (0, 69, "分析方法有误或缺乏逻辑")
            },
            'conclusion_validity': {
                'excellent': (90, 100, "结论与数据高度吻合，具有说服力"),
                'good': (80, 89, "结论基本符合数据，较为合理"),
                'fair': (70, 79, "结论与数据有一定关联"),
                'poor': (0, 69, "结论与数据不符或缺乏依据")
            },
            'presentation': {
                'excellent': (90, 100, "图表清晰，格式规范，表达准确"),
                'good': (80, 89, "图表较清晰，格式基本规范"),
                'fair': (70, 79, "图表一般，格式有待改进"),
                'poor': (0, 69, "图表不清晰，格式混乱")
            },
            'innovation': {
                'excellent': (90, 100, "实验设计或分析有明显创新"),
                'good': (80, 89, "有一定的创新思路"),
                'fair': (70, 79, "创新性一般"),
                'poor': (0, 69, "缺乏创新，完全按部就班")
            }
        }

    def evaluate_experiment_result(self, experiment_data: Dict, original_plan: str = "") -> Dict[str, Any]:
        """
        评估实验结果
        
        Args:
            experiment_data: 实验数据和结果
            original_plan: 原始实验方案
            
        Returns:
            评估结果字典
        """
        evaluation_result = {
            'overall_score': 0,
            'grade_level': 'C',
            'detailed_scores': {},
            'strengths': [],
            'weaknesses': [],
            'suggestions': [],
            'improvement_areas': [],
            'evaluation_summary': ""
        }
        
        # 1. 数据质量评估
        data_score, data_feedback = self._evaluate_data_quality(experiment_data)
        evaluation_result['detailed_scores']['data_quality'] = data_score
        
        # 2. 分析方法评估
        analysis_score, analysis_feedback = self._evaluate_analysis_method(experiment_data)
        evaluation_result['detailed_scores']['analysis_method'] = analysis_score
        
        # 3. 结论有效性评估
        conclusion_score, conclusion_feedback = self._evaluate_conclusion_validity(experiment_data, original_plan)
        evaluation_result['detailed_scores']['conclusion_validity'] = conclusion_score
        
        # 4. 展示质量评估
        presentation_score, presentation_feedback = self._evaluate_presentation(experiment_data)
        evaluation_result['detailed_scores']['presentation'] = presentation_score
        
        # 5. 创新性评估
        innovation_score, innovation_feedback = self._evaluate_innovation(experiment_data, original_plan)
        evaluation_result['detailed_scores']['innovation'] = innovation_score
        
        # 6. 计算总分
        overall_score = sum(
            score * self.evaluation_dimensions[dimension]
            for dimension, score in evaluation_result['detailed_scores'].items()
        )
        evaluation_result['overall_score'] = round(overall_score, 1)
        
        # 7. 确定等级
        evaluation_result['grade_level'] = self._determine_grade_level(overall_score)
        
        # 8. 收集反馈信息
        all_feedback = [data_feedback, analysis_feedback, conclusion_feedback, 
                       presentation_feedback, innovation_feedback]
        evaluation_result['strengths'], evaluation_result['weaknesses'] = self._extract_feedback(all_feedback)
        
        # 9. 生成改进建议
        evaluation_result['suggestions'] = self._generate_improvement_suggestions(
            evaluation_result['detailed_scores'], evaluation_result['weaknesses']
        )
        
        # 10. 识别改进领域
        evaluation_result['improvement_areas'] = self._identify_improvement_areas(
            evaluation_result['detailed_scores']
        )
        
        # 11. 生成评估总结
        evaluation_result['evaluation_summary'] = self._generate_evaluation_summary(
            evaluation_result['overall_score'], evaluation_result['grade_level'],
            evaluation_result['strengths'], evaluation_result['weaknesses']
        )
        
        return evaluation_result

    def _evaluate_data_quality(self, experiment_data: Dict) -> Tuple[float, Dict]:
        """评估数据质量"""
        score = 70  # 基础分数
        feedback = {'strengths': [], 'weaknesses': []}
        
        # 检查数据完整性
        data_points = experiment_data.get('measurements', [])
        if not data_points:
            score -= 30
            feedback['weaknesses'].append("缺少实验测量数据")
        else:
            if len(data_points) >= 5:
                score += 10
                feedback['strengths'].append("数据点数量充足")
            elif len(data_points) >= 3:
                score += 5
                feedback['strengths'].append("数据点数量基本足够")
            else:
                score -= 10
                feedback['weaknesses'].append("数据点数量不足")
        
        # 检查数据一致性
        if self._check_data_consistency(data_points):
            score += 10
            feedback['strengths'].append("数据一致性良好")
        else:
            score -= 5
            feedback['weaknesses'].append("数据存在异常值")
        
        # 检查数据精度
        precision_info = experiment_data.get('precision', {})
        if precision_info:
            score += 10
            feedback['strengths'].append("注重测量精度")
        
        # 检查重复测量
        repeated_measurements = experiment_data.get('repeated_measurements', False)
        if repeated_measurements:
            score += 15
            feedback['strengths'].append("进行了重复测量")
        else:
            feedback['weaknesses'].append("未进行重复测量")
        
        return min(max(score, 0), 100), feedback

    def _evaluate_analysis_method(self, experiment_data: Dict) -> Tuple[float, Dict]:
        """评估分析方法"""
        score = 75  # 基础分数
        feedback = {'strengths': [], 'weaknesses': []}
        
        # 检查分析方法的描述
        analysis_method = experiment_data.get('analysis_method', '')
        if analysis_method:
            score += 10
            feedback['strengths'].append("描述了分析方法")
        else:
            score -= 15
            feedback['weaknesses'].append("缺少分析方法描述")
        
        # 检查统计分析
        statistical_analysis = experiment_data.get('statistical_analysis', {})
        if statistical_analysis:
            if 'mean' in statistical_analysis:
                score += 5
                feedback['strengths'].append("计算了平均值")
            if 'std_deviation' in statistical_analysis:
                score += 5
                feedback['strengths'].append("计算了标准差")
            if 'error_analysis' in statistical_analysis:
                score += 10
                feedback['strengths'].append("进行了误差分析")
        else:
            feedback['weaknesses'].append("缺少统计分析")
        
        # 检查图表分析
        charts = experiment_data.get('charts', [])
        if charts:
            score += 10
            feedback['strengths'].append("使用了图表进行分析")
        
        # 检查理论对比
        theory_comparison = experiment_data.get('theory_comparison', '')
        if theory_comparison:
            score += 15
            feedback['strengths'].append("与理论值进行了对比")
        else:
            feedback['weaknesses'].append("未与理论值对比")
        
        return min(max(score, 0), 100), feedback

    def _evaluate_conclusion_validity(self, experiment_data: Dict, original_plan: str) -> Tuple[float, Dict]:
        """评估结论有效性"""
        score = 70  # 基础分数
        feedback = {'strengths': [], 'weaknesses': []}
        
        conclusion = experiment_data.get('conclusion', '')
        if not conclusion:
            score -= 30
            feedback['weaknesses'].append("缺少实验结论")
            return max(score, 0), feedback
        
        # 检查结论的完整性
        if len(conclusion) > 100:
            score += 10
            feedback['strengths'].append("结论描述详细")
        elif len(conclusion) < 50:
            score -= 10
            feedback['weaknesses'].append("结论过于简略")
        
        # 检查结论是否基于数据
        data_references = len(re.findall(r'数据|结果|测量|观察', conclusion))
        if data_references > 0:
            score += 15
            feedback['strengths'].append("结论基于实验数据")
        else:
            score -= 15
            feedback['weaknesses'].append("结论缺乏数据支撑")
        
        # 检查是否回答了原始问题
        if original_plan:
            purpose_keywords = re.findall(r'目的|目标|验证|测量|研究', original_plan)
            if purpose_keywords and any(keyword in conclusion for keyword in purpose_keywords):
                score += 15
                feedback['strengths'].append("结论回答了实验目的")
        
        # 检查局限性讨论
        limitations = experiment_data.get('limitations', '')
        if limitations:
            score += 10
            feedback['strengths'].append("讨论了实验局限性")
        else:
            feedback['weaknesses'].append("未讨论实验局限性")
        
        return min(max(score, 0), 100), feedback

    def _evaluate_presentation(self, experiment_data: Dict) -> Tuple[float, Dict]:
        """评估展示质量"""
        score = 75  # 基础分数
        feedback = {'strengths': [], 'weaknesses': []}
        
        # 检查图表质量
        charts = experiment_data.get('charts', [])
        if charts:
            score += 15
            feedback['strengths'].append("包含了图表")
            
            # 检查图表标题和标签
            chart_quality = experiment_data.get('chart_quality', {})
            if chart_quality.get('has_title', False):
                score += 5
                feedback['strengths'].append("图表有标题")
            if chart_quality.get('has_labels', False):
                score += 5
                feedback['strengths'].append("图表有轴标签")
        else:
            score -= 10
            feedback['weaknesses'].append("缺少图表展示")
        
        # 检查数据表格
        tables = experiment_data.get('tables', [])
        if tables:
            score += 10
            feedback['strengths'].append("使用了数据表格")
        
        # 检查格式规范性
        formatting = experiment_data.get('formatting', {})
        if formatting.get('units_consistent', False):
            score += 5
            feedback['strengths'].append("单位使用一致")
        if formatting.get('significant_figures', False):
            score += 5
            feedback['strengths'].append("注意了有效数字")
        
        # 检查组织结构
        structure = experiment_data.get('structure', {})
        if structure.get('well_organized', False):
            score += 10
            feedback['strengths'].append("结构组织良好")
        
        return min(max(score, 0), 100), feedback

    def _evaluate_innovation(self, experiment_data: Dict, original_plan: str) -> Tuple[float, Dict]:
        """评估创新性"""
        score = 60  # 基础分数
        feedback = {'strengths': [], 'weaknesses': []}
        
        # 检查方法创新
        method_innovation = experiment_data.get('method_innovation', '')
        if method_innovation:
            score += 20
            feedback['strengths'].append("在方法上有创新")
        
        # 检查分析创新
        analysis_innovation = experiment_data.get('analysis_innovation', '')
        if analysis_innovation:
            score += 15
            feedback['strengths'].append("在分析上有创新思路")
        
        # 检查额外的探索
        additional_exploration = experiment_data.get('additional_exploration', [])
        if additional_exploration:
            score += 15
            feedback['strengths'].append("进行了额外的探索")
        
        # 检查改进建议
        improvement_suggestions = experiment_data.get('improvement_suggestions', '')
        if improvement_suggestions:
            score += 10
            feedback['strengths'].append("提出了改进建议")
        
        # 如果没有明显创新，给出中等分数
        if score == 60:
            feedback['weaknesses'].append("创新性有待提高")
        
        return min(max(score, 0), 100), feedback

    def _check_data_consistency(self, data_points: List) -> bool:
        """检查数据一致性"""
        if len(data_points) < 3:
            return True  # 数据太少无法判断
        
        try:
            # 转换为数值列表
            numeric_data = []
            for point in data_points:
                if isinstance(point, (int, float)):
                    numeric_data.append(float(point))
                elif isinstance(point, dict) and 'value' in point:
                    numeric_data.append(float(point['value']))
            
            if len(numeric_data) < 3:
                return True
            
            # 使用统计方法检查异常值
            mean = np.mean(numeric_data)
            std = np.std(numeric_data)
            
            # 如果所有数据点都在2个标准差内，认为一致性良好
            for value in numeric_data:
                if abs(value - mean) > 2 * std:
                    return False
            
            return True
        except:
            return True  # 无法分析时假设一致

    def _determine_grade_level(self, score: float) -> str:
        """根据分数确定等级"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"

    def _extract_feedback(self, all_feedback: List[Dict]) -> Tuple[List[str], List[str]]:
        """提取所有反馈中的优点和缺点"""
        strengths = []
        weaknesses = []
        
        for feedback in all_feedback:
            if isinstance(feedback, dict):
                strengths.extend(feedback.get('strengths', []))
                weaknesses.extend(feedback.get('weaknesses', []))
        
        # 去重并限制数量
        strengths = list(set(strengths))[:5]
        weaknesses = list(set(weaknesses))[:5]
        
        return strengths, weaknesses

    def _generate_improvement_suggestions(self, detailed_scores: Dict, weaknesses: List[str]) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        # 基于分数的建议
        for dimension, score in detailed_scores.items():
            if score < 70:
                dimension_suggestions = {
                    'data_quality': "建议增加数据点数量，进行重复测量，注意测量精度",
                    'analysis_method': "建议使用更科学的分析方法，进行统计分析和误差分析",
                    'conclusion_validity': "建议基于实验数据得出结论，讨论结果的意义和局限性",
                    'presentation': "建议改进图表质量，注意格式规范，清晰表达结果",
                    'innovation': "建议在实验方法或分析上尝试创新，提出改进思路"
                }
                suggestions.append(dimension_suggestions.get(dimension, "需要在这个方面加强"))
        
        # 基于缺点的建议
        weakness_suggestions = {
            "缺少实验测量数据": "请确保收集足够的实验数据",
            "数据点数量不足": "建议增加测量次数",
            "未进行重复测量": "重复测量可以提高数据可靠性",
            "缺少分析方法描述": "请详细描述数据分析的方法和过程",
            "缺少实验结论": "请基于实验结果得出明确的结论",
            "缺少图表展示": "使用图表可以更直观地展示结果"
        }
        
        for weakness in weaknesses:
            if weakness in weakness_suggestions:
                suggestions.append(weakness_suggestions[weakness])
        
        return list(set(suggestions))[:6]  # 去重并限制数量

    def _identify_improvement_areas(self, detailed_scores: Dict) -> List[str]:
        """识别需要改进的领域"""
        improvement_areas = []
        
        # 找出分数最低的几个维度
        sorted_scores = sorted(detailed_scores.items(), key=lambda x: x[1])
        
        for dimension, score in sorted_scores:
            if score < 80:
                area_names = {
                    'data_quality': '数据质量',
                    'analysis_method': '分析方法',
                    'conclusion_validity': '结论有效性',
                    'presentation': '展示质量',
                    'innovation': '创新性'
                }
                improvement_areas.append(area_names.get(dimension, dimension))
        
        return improvement_areas[:3]  # 最多返回3个需要改进的领域

    def _generate_evaluation_summary(self, overall_score: float, grade_level: str, 
                                   strengths: List[str], weaknesses: List[str]) -> str:
        """生成评估总结"""
        summary = f"本次实验评估总分为{overall_score}分，等级为{grade_level}。\n\n"
        
        if strengths:
            summary += "实验优点：\n"
            for i, strength in enumerate(strengths[:3], 1):
                summary += f"{i}. {strength}\n"
            summary += "\n"
        
        if weaknesses:
            summary += "需要改进的方面：\n"
            for i, weakness in enumerate(weaknesses[:3], 1):
                summary += f"{i}. {weakness}\n"
            summary += "\n"
        
        # 根据等级给出总体评价
        grade_comments = {
            'A': "优秀的实验报告，各方面表现都很出色。",
            'B': "良好的实验报告，大部分方面表现较好。",
            'C': "合格的实验报告，基本达到要求，但仍有改进空间。",
            'D': "实验报告基本完成，但存在较多问题需要改进。",
            'F': "实验报告存在严重问题，需要重新完善。"
        }
        
        summary += grade_comments.get(grade_level, "请继续努力提高实验水平。")
        
        return summary