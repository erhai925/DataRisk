#!/usr/bin/env python3
"""
调试风险分析数据结构
"""
import urllib.request
import json

def debug_data():
    """调试风险分析数据"""
    url = "http://localhost:8000/api/risk-analysis/risk-analyses"
    
    try:
        req = urllib.request.Request(url)
        req.add_header('Accept', 'application/json')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.getcode() == 200:
                data = json.loads(response.read().decode('utf-8'))
                
                if data and len(data) > 0:
                    first = data[0]
                    print("=" * 60)
                    print("第一个风险分析的完整数据结构:")
                    print("=" * 60)
                    print(f"ID: {first.get('id')}")
                    print(f"名称: {first.get('analysis_name')}")
                    print(f"\nrisk_matrix_config 类型: {type(first.get('risk_matrix_config'))}")
                    print(f"risk_matrix_config 值: {first.get('risk_matrix_config')}")
                    
                    matrix_config = first.get('risk_matrix_config')
                    if matrix_config:
                        if isinstance(matrix_config, str):
                            print("\n⚠ 警告: risk_matrix_config 是字符串，尝试解析...")
                            try:
                                matrix_config = json.loads(matrix_config)
                                print("解析成功!")
                            except:
                                print("解析失败!")
                        print(f"matrix_config 类型: {type(matrix_config)}")
                        print(f"matrix_config 键: {matrix_config.keys() if isinstance(matrix_config, dict) else 'N/A'}")
                        if isinstance(matrix_config, dict):
                            matrix = matrix_config.get('matrix')
                            print(f"matrix 类型: {type(matrix)}")
                            print(f"matrix 值: {matrix}")
                            if matrix:
                                print(f"matrix 长度: {len(matrix)}")
                                if len(matrix) > 0:
                                    print(f"第一行: {matrix[0]}")
                    
                    print(f"\nanalysis_result 类型: {type(first.get('analysis_result'))}")
                    print(f"analysis_result 值: {first.get('analysis_result')}")
                    
                    analysis_result = first.get('analysis_result')
                    if analysis_result:
                        if isinstance(analysis_result, str):
                            print("\n⚠ 警告: analysis_result 是字符串，尝试解析...")
                            try:
                                analysis_result = json.loads(analysis_result)
                                print("解析成功!")
                            except:
                                print("解析失败!")
                        print(f"analysis_result 类型: {type(analysis_result)}")
                        print(f"analysis_result 键: {analysis_result.keys() if isinstance(analysis_result, dict) else 'N/A'}")
                        if isinstance(analysis_result, dict):
                            trend = analysis_result.get('risk_trend')
                            print(f"risk_trend 类型: {type(trend)}")
                            print(f"risk_trend 值: {trend}")
                            if trend:
                                print(f"risk_trend 长度: {len(trend)}")
                                if len(trend) > 0:
                                    print(f"第一个趋势点: {trend[0]}")
                                    print(f"最后一个趋势点: {trend[-1]}")
                else:
                    print("没有风险分析数据")
                    
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_data()






