# pet_detector.py
import cv2
import torch
from ultralytics import YOLO
from datetime import datetime
import numpy as np
import json

class PetBehaviorDetector:
    """宠物行为检测器 - 基于YOLOv8"""
    
    def __init__(self, model_path='yolov8n.pt'):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"使用设备: {self.device}")
        
        try:
            self.model = YOLO(model_path)
            self.model.to(self.device)
        except Exception as e:
            print(f"模型加载失败: {e}")
            print("将自动下载YOLOv8n模型...")
            self.model = YOLO('yolov8n.pt')
        
        # 宠物行为类别定义
        self.behavior_classes = {
            'normal': '正常',
            'eating': '进食',
            'sleeping': '睡眠',
            'playing': '玩耍',
            'scratching': '抓挠',
            'limping': '跛行',
            'shaking': '抽搐',
            'vomiting': '呕吐',
            'lethargy': '精神萎靡'
        }
        
        # 告警阈值
        self.alert_threshold = 0.75
        self.abnormal_behaviors = ['shaking', 'vomiting', 'lethargy', 'limping']
    
    def analyze_frame(self, frame):
        """分析单帧画面"""
        results = self.model(frame, verbose=False)
        
        detections = []
        alerts = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = result.names[cls]
                
                detection = {
                    'class': class_name,
                    'confidence': round(conf, 3),
                    'bbox': box.xyxy[0].tolist(),
                    'timestamp': datetime.now().isoformat()
                }
                
                detections.append(detection)
                
                # 异常行为检测
                if class_name in self.abnormal_behaviors and conf > self.alert_threshold:
                    alerts.append({
                        'type': 'abnormal_behavior',
                        'behavior': class_name,
                        'confidence': conf,
                        'severity': 'high' if conf > 0.9 else 'medium'
                    })
        
        return {
            'detections': detections,
            'alerts': alerts,
            'alert_needed': len(alerts) > 0
        }
    
    def process_video(self, video_path, output_path=None):
        """处理视频文件"""
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")
        
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        results = []
        frame_count = 0
        
        print(f"开始处理视频: {video_path}")
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # 每5帧分析一次（降低计算压力）
            if frame_count % 5 == 0:
                analysis = self.analyze_frame(frame)
                results.append(analysis)
                
                # 绘制检测框
                for det in analysis['detections']:
                    x1, y1, x2, y2 = map(int, det['bbox'])
                    color = (0, 255, 0) if det['class'] not in self.abnormal_behaviors else (0, 0, 255)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(frame, f"{det['class']} {det['confidence']:.2f}", 
                               (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                # 显示进度
                if frame_count % 150 == 0:
                    print(f"已处理 {frame_count} 帧")
            
            if output_path:
                out.write(frame)
            
            frame_count += 1
        
        cap.release()
        if output_path:
            out.release()
        
        print(f"视频处理完成，共 {frame_count} 帧")
        return results
    
    def analyze_image(self, image_path):
        """分析单张图片"""
        frame = cv2.imread(image_path)
        if frame is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        return self.analyze_frame(frame)


# 命令行使用示例
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='宠物行为检测')
    parser.add_argument('--input', '-i', required=True, help='输入视频或图片路径')
    parser.add_argument('--output', '-o', help='输出视频路径（可选）')
    parser.add_argument('--model', '-m', default='yolov8n.pt', help='模型路径')
    
    args = parser.parse_args()
    
    # 初始化检测器
    detector = PetBehaviorDetector(args.model)
    
    # 判断输入类型
    if args.input.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
        # 视频
        results = detector.process_video(args.input, args.output)
        
        # 保存分析结果
        result_path = args.input.replace('.mp4', '_analysis.json')
        with open(result_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n分析结果已保存到: {result_path}")
        
        # 统计告警
        total_alerts = sum(len(r['alerts']) for r in results)
        print(f"共检测到 {total_alerts} 次异常行为")
        
    else:
        # 图片
        result = detector.analyze_image(args.input)
        print(json.dumps(result, ensure_ascii=False, indent=2))
