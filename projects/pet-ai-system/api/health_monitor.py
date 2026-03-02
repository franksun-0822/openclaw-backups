# health_monitor.py
import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.ensemble import IsolationForest
import json
from datetime import datetime, timedelta

class PetHealthMonitor:
    """宠物健康监测 - 基于时序分析和异常检测"""
    
    def __init__(self):
        # 健康指标阈值
        self.thresholds = {
            'daily_activity': 3600,  # 日均活动步数
            'sleep_hours': 12,  # 睡眠时长（小时）
            'eating_times': 3,  # 进食次数
            'water_ml': 200,  # 饮水量（ml）
        }
    
    def analyze_activity_trend(self, activity_data):
        """分析活动趋势
        
        Args:
            activity_data: list of dict, 包含 'timestamp' 和 'activity_count'
        
        Returns:
            dict: 包含预测、异常检测和趋势分析
        """
        df = pd.DataFrame(activity_data)
        df['ds'] = pd.to_datetime(df['timestamp'])
        df['y'] = df['activity_count']
        
        if len(df) < 2:
            return {
                'error': '数据点不足，至少需要2个数据点',
                'forecast': [],
                'anomalies': [],
                'trend': 'unknown'
            }
        
        try:
            # 使用Prophet进行时序预测
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=False,
                interval_width=0.95,
                changepoint_prior_scale=0.05
            )
            
            model.fit(df)
            
            # 预测未来7天
            future = model.make_future_dataframe(periods=7)
            forecast = model.predict(future)
            
            # 检测异常（使用Isolation Forest）
            if len(df) >= 10:
                anomaly_detector = IsolationForest(
                    contamination=0.1, 
                    random_state=42
                )
                df['anomaly'] = anomaly_detector.fit_predict(df[['y']])
                anomalies = df[df['anomaly'] == -1]
            else:
                anomalies = pd.DataFrame()
            
            # 趋势判断
            first_week = forecast['yhat'].iloc[:7].mean()
            last_week = forecast['yhat'].iloc[-7:].mean()
            
            if last_week > first_week * 1.1:
                trend = 'increasing'
            elif last_week < first_week * 0.9:
                trend = 'decreasing'
            else:
                trend = 'stable'
            
            return {
                'forecast': forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_dict('records'),
                'anomalies': anomalies[['ds', 'y']].to_dict('records') if not anomalies.empty else [],
                'trend': trend,
                'trend_change': ((last_week - first_week) / first_week * 100) if first_week > 0 else 0
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'forecast': [],
                'anomalies': [],
                'trend': 'unknown'
            }
    
    def health_score(self, metrics):
        """计算健康评分
        
        Args:
            metrics: dict, 包含各项健康指标
            
        Returns:
            dict: 健康评分和分析
        """
        scores = {
            'activity': min(metrics.get('daily_activity', 0) / self.thresholds['daily_activity'], 1.0) * 25,
            'sleep': min(metrics.get('sleep_hours', 0) / self.thresholds['sleep_hours'], 1.0) * 25,
            'eating': 25 if metrics.get('eating_normal', True) else 15,
            'behavior': 25 if not metrics.get('abnormal_detected', False) else 10
        }
        
        total_score = sum(scores.values())
        
        # 等级评定
        if total_score >= 90:
            grade = 'A'
            status = '优秀'
        elif total_score >= 75:
            grade = 'B'
            status = '良好'
        elif total_score >= 60:
            grade = 'C'
            status = '一般'
        else:
            grade = 'D'
            status = '需关注'
        
        return {
            'total_score': round(total_score, 1),
            'grade': grade,
            'status': status,
            'breakdown': {k: round(v, 1) for k, v in scores.items()},
            'recommendations': self._generate_recommendations(scores, metrics)
        }
    
    def _generate_recommendations(self, scores, metrics):
        """生成健康建议"""
        recommendations = []
        
        if scores['activity'] < 20:
            recommendations.append({
                'category': '运动',
                'issue': '活动量不足',
                'suggestion': '建议增加户外活动时间，每天至少散步30分钟',
                'priority': 'high'
            })
        elif scores['activity'] > 24:
            recommendations.append({
                'category': '运动',
                'issue': '活动量过大',
                'suggestion': '注意适当休息，避免过度运动',
                'priority': 'medium'
            })
        
        if scores['sleep'] < 20:
            recommendations.append({
                'category': '睡眠',
                'issue': '睡眠不足',
                'suggestion': '建议检查睡眠环境，保持安静舒适',
                'priority': 'medium'
            })
        
        if scores['eating'] < 20:
            recommendations.append({
                'category': '饮食',
                'issue': '食欲不振',
                'suggestion': '建议就医检查，可能肠胃不适',
                'priority': 'high'
            })
        
        if scores['behavior'] < 20:
            recommendations.append({
                'category': '行为',
                'issue': '异常行为',
                'suggestion': '检测到异常行为，建议密切观察或咨询兽医',
                'priority': 'high'
            })
        
        if not recommendations:
            recommendations.append({
                'category': '整体',
                'issue': '无',
                'suggestion': '健康状况良好，继续保持当前养护方式',
                'priority': 'low'
            })
        
        return recommendations
    
    def generate_weekly_report(self, pet_data):
        """生成周健康报告"""
        report = {
            'pet_name': pet_data.get('name', '未知'),
            'report_date': datetime.now().isoformat(),
            'period': '7天',
            'health_score': self.health_score(pet_data),
            'activity_analysis': self.analyze_activity_trend(
                pet_data.get('activity_history', [])
            ) if pet_data.get('activity_history') else None,
            'summary': '',
            'next_steps': []
        }
        
        # 生成总结
        score = report['health_score']['total_score']
        if score >= 80:
            report['summary'] = f"{report['pet_name']}本周健康状况良好，各项指标正常。"
        elif score >= 60:
            report['summary'] = f"{report['pet_name']}本周健康状况一般，需关注部分指标。"
        else:
            report['summary'] = f"{report['pet_name']}本周健康状况需要关注，建议进一步检查。"
        
        return report


# 命令行使用示例
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='宠物健康监测')
    parser.add_argument('--activity', type=int, default=3000, help='日均活动量')
    parser.add_argument('--sleep', type=float, default=10, help='睡眠时长')
    parser.add_argument('--eating', action='store_true', help='进食正常')
    parser.add_argument('--abnormal', action='store_true', help='检测到异常')
    
    args = parser.parse_args()
    
    monitor = PetHealthMonitor()
    
    metrics = {
        'daily_activity': args.activity,
        'sleep_hours': args.sleep,
        'eating_normal': args.eating,
        'abnormal_detected': args.abnormal
    }
    
    result = monitor.health_score(metrics)
    print(json.dumps(result, ensure_ascii=False, indent=2))
