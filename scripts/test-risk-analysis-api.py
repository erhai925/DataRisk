#!/usr/bin/env python3
"""
测试风险分析 API 数据
"""
import urllib.request
import urllib.error
import json
import sys

def test_api():
    """测试风险分析 API"""
    url = "http://localhost:8000/api/risk-analysis/risk-analyses"
    
    try:
        req = urllib.request.Request(url)
        req.add_header('Accept', 'application/json')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            status_code = response.getcode()
            content_type = response.headers.get('Content-Type', 'unknown')
            
            print(f"状态码: {status_code}")
            print(f"Content-Type: {content_type}")
            
            if status_code == 200:
                try:
                    data = json.loads(response.read().decode('utf-8'))
                    print(f"\n风险分析数量: {len(data)}")
                    
                    if data and len(data) > 0:
                        first = data[0]
                        print(f"\n第一个风险分析:")
                        print(f"  - ID: {first.get('id')}")
                        print(f"  - 名称: {first.get('analysis_name')}")
                        print(f"  - 有风险矩阵配置: {'risk_matrix_config' in first and first['risk_matrix_config'] is not None}")
                        print(f"  - 有分析结果: {'analysis_result' in first and first['analysis_result'] is not None}")
                        
                    matrix_config = first.get('risk_matrix_config')
                    if matrix_config:
                        # 检查是否是字符串
                        if isinstance(matrix_config, str):
                            print(f"  - ⚠ 警告: risk_matrix_config 是字符串类型")
                            try:
                                import json
                                matrix_config = json.loads(matrix_config)
                                print(f"  - ✓ 成功解析为字典")
                            except:
                                print(f"  - ✗ 解析失败")
                        else:
                            print(f"  - ✓ risk_matrix_config 是字典类型")
                        
                        if isinstance(matrix_config, dict):
                            matrix = matrix_config.get('matrix', [])
                            print(f"  - 矩阵行数: {len(matrix)}")
                            if matrix:
                                print(f"  - 矩阵列数: {len(matrix[0]) if matrix[0] else 0}")
                                print(f"  - 矩阵示例（第一行第一列）: {matrix[0][0] if matrix[0] else 'N/A'}")
                        else:
                            print(f"  - ✗ matrix_config 不是字典: {type(matrix_config)}")
                    else:
                        print(f"  - ✗ risk_matrix_config 为空")
                    
                    analysis_result = first.get('analysis_result')
                    if analysis_result:
                        # 检查是否是字符串
                        if isinstance(analysis_result, str):
                            print(f"  - ⚠ 警告: analysis_result 是字符串类型")
                            try:
                                import json
                                analysis_result = json.loads(analysis_result)
                                print(f"  - ✓ 成功解析为字典")
                            except:
                                print(f"  - ✗ 解析失败")
                        else:
                            print(f"  - ✓ analysis_result 是字典类型")
                        
                        if isinstance(analysis_result, dict):
                            trend = analysis_result.get('risk_trend', [])
                            print(f"  - 趋势数据点数: {len(trend)}")
                            if trend:
                                print(f"  - 第一个趋势点: {trend[0]}")
                                print(f"  - 最后一个趋势点: {trend[-1]}")
                        else:
                            print(f"  - ✗ analysis_result 不是字典: {type(analysis_result)}")
                    else:
                        print(f"  - ✗ analysis_result 为空")
                    else:
                        print("\n⚠ 警告: 没有风险分析数据")
                        print("请运行: make init-full-test-data")
                except json.JSONDecodeError as e:
                    print(f"\n✗ JSON 解析失败: {e}")
                    body = response.read().decode('utf-8')
                    print(f"响应内容: {body[:500]}")
            else:
                print(f"\n✗ 请求失败: {status_code}")
                body = response.read().decode('utf-8')
                print(f"响应内容: {body[:500]}")
                
    except urllib.error.URLError as e:
        if isinstance(e.reason, ConnectionRefusedError) or 'Connection refused' in str(e):
            print("✗ 无法连接到服务器")
            print("请确保 API Gateway (端口 8000) 正在运行")
        else:
            print(f"✗ 网络错误: {e}")
    except Exception as e:
        print(f"✗ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api()

