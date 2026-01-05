import React, { useState, useEffect } from 'react'
import { Table, Tag, Card, Statistic, Row, Col, Spin, message, Tabs } from 'antd'
import { riskAnalysisApi, riskItemApi } from '../utils/api'
import ReactECharts from 'echarts-for-react'

const { TabPane } = Tabs

const RiskAnalysis: React.FC = () => {
  const [analyses, setAnalyses] = useState<any[]>([])
  const [riskItems, setRiskItems] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const [analysesData, riskItemsData] = await Promise.all([
        riskAnalysisApi.list().catch((err) => {
          console.error('加载风险分析失败:', err)
          return []
        }),
        riskItemApi.list().catch((err) => {
          console.error('加载风险项失败:', err)
          return []
        }),
      ])
      console.log('风险分析数据:', analysesData)
      console.log('风险项数据:', riskItemsData)
      console.log('风险分析数据长度:', analysesData?.length || 0)
      console.log('风险项数据长度:', riskItemsData?.length || 0)
      
      // 检查第一个风险分析的数据结构
      if (analysesData && analysesData.length > 0) {
        const first = analysesData[0]
        // 尝试解析 JSON 字段（如果是字符串）
        let matrixConfig = first.risk_matrix_config
        if (typeof matrixConfig === 'string') {
          try {
            matrixConfig = JSON.parse(matrixConfig)
          } catch (e) {
            console.error('解析 risk_matrix_config 失败:', e)
          }
        }
        
        let analysisResult = first.analysis_result
        if (typeof analysisResult === 'string') {
          try {
            analysisResult = JSON.parse(analysisResult)
          } catch (e) {
            console.error('解析 analysis_result 失败:', e)
          }
        }
        
        console.log('第一个风险分析详情:', {
          id: first.id,
          analysis_name: first.analysis_name,
          has_risk_matrix_config: !!matrixConfig,
          risk_matrix_config_type: typeof matrixConfig,
          risk_matrix_config_keys: matrixConfig ? Object.keys(matrixConfig) : [],
          has_matrix: matrixConfig?.matrix ? true : false,
          matrix_length: matrixConfig?.matrix?.length || 0,
          has_analysis_result: !!analysisResult,
          analysis_result_type: typeof analysisResult,
          analysis_result_keys: analysisResult ? Object.keys(analysisResult) : [],
          has_risk_trend: !!analysisResult?.risk_trend,
          risk_trend_length: analysisResult?.risk_trend?.length || 0,
          risk_trend_sample: analysisResult?.risk_trend?.[0]
        })
      }
      
      // 预处理数据：确保 JSON 字段被正确解析
      const processedAnalyses = (analysesData || []).map((analysis: any) => {
        // 处理 risk_matrix_config
        if (analysis.risk_matrix_config && typeof analysis.risk_matrix_config === 'string') {
          try {
            analysis.risk_matrix_config = JSON.parse(analysis.risk_matrix_config)
          } catch (e) {
            console.error('解析 risk_matrix_config 失败:', e)
          }
        }
        
        // 处理 analysis_result
        if (analysis.analysis_result && typeof analysis.analysis_result === 'string') {
          try {
            analysis.analysis_result = JSON.parse(analysis.analysis_result)
          } catch (e) {
            console.error('解析 analysis_result 失败:', e)
          }
        }
        
        return analysis
      })
      
      console.log('处理后的风险分析数据:', processedAnalyses)
      if (processedAnalyses.length > 0) {
        const first = processedAnalyses[0]
        console.log('处理后的第一个分析:', {
          id: first.id,
          has_matrix_config: !!first.risk_matrix_config,
          matrix_config_type: typeof first.risk_matrix_config,
          has_matrix: !!first.risk_matrix_config?.matrix,
          matrix_length: first.risk_matrix_config?.matrix?.length || 0,
          has_analysis_result: !!first.analysis_result,
          analysis_result_type: typeof first.analysis_result,
          has_risk_trend: !!first.analysis_result?.risk_trend,
          risk_trend_length: first.analysis_result?.risk_trend?.length || 0
        })
        console.log('第一个分析的完整 risk_matrix_config:', JSON.stringify(first.risk_matrix_config, null, 2))
        console.log('第一个分析的完整 analysis_result:', JSON.stringify(first.analysis_result, null, 2))
      }
      
      setAnalyses(processedAnalyses)
      setRiskItems(riskItemsData || [])
      
      if ((!analysesData || analysesData.length === 0) && (!riskItemsData || riskItemsData.length === 0)) {
        message.warning('暂无风险分析数据，请先运行测试数据初始化脚本: make init-full-test-data')
      } else {
        console.log('数据加载成功:', {
          analysesCount: analysesData?.length || 0,
          riskItemsCount: riskItemsData?.length || 0
        })
      }
    } catch (error: any) {
      console.error('加载数据失败:', error)
      message.error('加载数据失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const getRiskLevelColor = (level: string) => {
    const colorMap: Record<string, string> = {
      very_high: '#cf1322',
      high: '#ff4d4f',
      medium: '#faad14',
      low: '#52c41a',
      very_low: '#73d13d',
    }
    return colorMap[level] || '#d9d9d9'
  }

  const getRiskLevelText = (level: string) => {
    const textMap: Record<string, string> = {
      very_high: '极高',
      high: '高',
      medium: '中',
      low: '低',
      very_low: '极低',
    }
    return textMap[level] || level
  }

  // 统计风险项分布
  const riskStats = {
    total: riskItems.length,
    veryHigh: riskItems.filter((r: any) => {
      const level = typeof r.risk_level === 'object' && r.risk_level?.value ? r.risk_level.value : r.risk_level
      return level === 'very_high' || level === 'VERY_HIGH'
    }).length,
    high: riskItems.filter((r: any) => {
      const level = typeof r.risk_level === 'object' && r.risk_level?.value ? r.risk_level.value : r.risk_level
      return level === 'high' || level === 'HIGH'
    }).length,
    medium: riskItems.filter((r: any) => {
      const level = typeof r.risk_level === 'object' && r.risk_level?.value ? r.risk_level.value : r.risk_level
      return level === 'medium' || level === 'MEDIUM'
    }).length,
    low: riskItems.filter((r: any) => {
      const level = typeof r.risk_level === 'object' && r.risk_level?.value ? r.risk_level.value : r.risk_level
      return level === 'low' || level === 'LOW'
    }).length,
    veryLow: riskItems.filter((r: any) => {
      const level = typeof r.risk_level === 'object' && r.risk_level?.value ? r.risk_level.value : r.risk_level
      return level === 'very_low' || level === 'VERY_LOW'
    }).length,
  }

  // 风险分布饼图配置
  const riskDistributionPieOption = () => {
    const data = [
      { value: riskStats.veryHigh, name: '极高风险', itemStyle: { color: '#cf1322' } },
      { value: riskStats.high, name: '高风险', itemStyle: { color: '#ff4d4f' } },
      { value: riskStats.medium, name: '中风险', itemStyle: { color: '#faad14' } },
      { value: riskStats.low, name: '低风险', itemStyle: { color: '#52c41a' } },
      { value: riskStats.veryLow, name: '极低风险', itemStyle: { color: '#73d13d' } },
    ].filter(item => item.value > 0)
    
    if (data.length === 0) {
      return {
        title: {
          text: '风险等级分布',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }
    
    return {
      title: {
        text: '风险等级分布',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        top: 'middle'
      },
      series: [
        {
          name: '风险分布',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: true,
            formatter: '{b}\n{d}%'
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 16,
              fontWeight: 'bold'
            }
          },
          data: data
        }
      ]
    }
  }

  // 风险趋势图配置
  const riskTrendOption = () => {
    if (analyses.length === 0) {
      return {
        title: {
          text: '风险趋势分析',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }

    // 尝试从多个来源获取趋势数据
    let trendData: any[] = []
    
    // 首先尝试从 analysis_result.risk_trend 获取
    for (const analysis of analyses) {
      console.log('检查风险分析:', {
        id: analysis.id,
        name: analysis.analysis_name,
        has_analysis_result: !!analysis.analysis_result,
        analysis_result_type: typeof analysis.analysis_result,
        analysis_result_value: analysis.analysis_result,
        analysis_result_keys: analysis.analysis_result ? Object.keys(analysis.analysis_result) : []
      })
      
      // 处理 analysis_result 可能是字符串的情况
      let analysisResult = analysis.analysis_result
      if (typeof analysisResult === 'string') {
        try {
          analysisResult = JSON.parse(analysisResult)
          console.log('✓ 成功解析 analysis_result 字符串为对象')
        } catch (e) {
          console.error('✗ 解析 analysis_result 字符串失败:', e)
          continue
        }
      }
      
      if (analysisResult) {
        console.log('analysis_result 内容:', analysisResult)
        console.log('analysis_result 的所有键:', Object.keys(analysisResult))
        console.log('analysis_result 的完整内容:', JSON.stringify(analysisResult, null, 2))
        if (analysisResult.risk_trend) {
          console.log('找到 risk_trend:', analysisResult.risk_trend)
          if (Array.isArray(analysisResult.risk_trend)) {
            trendData = analysisResult.risk_trend
            console.log('✓ 使用趋势数据，长度:', trendData.length)
            if (trendData.length > 0) {
              console.log('趋势数据示例:', trendData[0], trendData[trendData.length - 1])
            }
            break
          } else {
            console.warn('risk_trend 不是数组:', typeof analysisResult.risk_trend)
          }
        } else {
          console.warn('analysis_result 中没有 risk_trend 字段')
          console.log('analysis_result 的所有键:', Object.keys(analysisResult))
        }
      } else {
        console.warn('analysis_result 为空')
      }
    }
    
    // 如果还没有数据，尝试从 RiskTrendAnalysis 获取（如果有的话）
    if (trendData.length === 0) {
      console.warn('未找到风险趋势数据，请检查数据格式')
      console.log('所有分析的数据结构:', analyses.map(a => ({
        id: a.id,
        has_analysis_result: !!a.analysis_result,
        has_risk_trend: !!a.analysis_result?.risk_trend
      })))
    }
    if (trendData.length === 0) {
      return {
        title: {
          text: '风险趋势分析',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无趋势数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }
    
    return {
      title: {
        text: '风险趋势分析',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params: any) => {
          const param = params[0]
          return `${param.name}<br/>风险评分: ${(param.value * 100).toFixed(1)}%`
        }
      },
      xAxis: {
        type: 'category',
        data: trendData.map((item: any) => item.date),
        axisLabel: {
          rotate: 45
        }
      },
      yAxis: {
        type: 'value',
        min: 0,
        max: 1,
        axisLabel: {
          formatter: (value: number) => `${(value * 100).toFixed(0)}%`
        }
      },
      series: [
        {
          name: '风险评分',
          type: 'line',
          data: trendData.map((item: any) => item.score),
          smooth: true,
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(255, 77, 79, 0.3)' },
                { offset: 1, color: 'rgba(255, 77, 79, 0.1)' }
              ]
            }
          },
          lineStyle: {
            color: '#ff4d4f',
            width: 3
          },
          itemStyle: {
            color: '#ff4d4f'
          },
          markLine: {
            data: [
              { yAxis: 0.8, name: '极高风险线', lineStyle: { color: '#cf1322', type: 'dashed' } },
              { yAxis: 0.6, name: '高风险线', lineStyle: { color: '#ff4d4f', type: 'dashed' } },
              { yAxis: 0.4, name: '中风险线', lineStyle: { color: '#faad14', type: 'dashed' } }
            ]
          }
        }
      ]
    }
  }

  // 风险矩阵热力图配置
  const riskMatrixOption = () => {
    console.log('=== riskMatrixOption 被调用 ===')
    console.log('analyses 长度:', analyses.length)
    
    if (analyses.length === 0) {
      return {
        title: {
          text: '风险矩阵',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }
    
    // 尝试从多个来源获取矩阵数据
    let matrix: any[] = []
    
    for (const analysis of analyses) {
      console.log('检查风险矩阵配置:', {
        id: analysis.id,
        name: analysis.analysis_name,
        has_risk_matrix_config: !!analysis.risk_matrix_config,
        risk_matrix_config_type: typeof analysis.risk_matrix_config,
        risk_matrix_config_value: analysis.risk_matrix_config
      })
      
      // 处理 risk_matrix_config 可能是字符串的情况
      let matrixConfig = analysis.risk_matrix_config
      if (typeof matrixConfig === 'string') {
        try {
          matrixConfig = JSON.parse(matrixConfig)
          console.log('✓ 成功解析 risk_matrix_config 字符串为对象')
        } catch (e) {
          console.error('✗ 解析 risk_matrix_config 字符串失败:', e)
          continue
        }
      }
      
      if (matrixConfig) {
        console.log('risk_matrix_config 内容:', matrixConfig)
        console.log('risk_matrix_config 的键:', Object.keys(matrixConfig))
        console.log('risk_matrix_config 的完整内容:', JSON.stringify(matrixConfig, null, 2))
        if (matrixConfig.matrix) {
          console.log('找到 matrix:', matrixConfig.matrix)
          if (Array.isArray(matrixConfig.matrix)) {
            matrix = matrixConfig.matrix
            console.log('✓ 使用矩阵数据，行数:', matrix.length)
            if (matrix.length > 0) {
              console.log('矩阵第一行:', matrix[0])
              console.log('矩阵第一行长度:', matrix[0]?.length)
            }
            break
          } else {
            console.warn('matrix 不是数组:', typeof matrixConfig.matrix)
          }
        } else {
          console.warn('risk_matrix_config 中没有 matrix 字段')
          console.log('risk_matrix_config 的所有键:', Object.keys(matrixConfig))
        }
      } else {
        console.warn('risk_matrix_config 为空')
      }
    }
    
    if (matrix.length === 0) {
      return {
        title: {
          text: '风险矩阵',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无矩阵数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }
    
    const data: any[] = []
    const colors: string[] = []
    
    matrix.forEach((row: any[], i: number) => {
      row.forEach((cell: any, j: number) => {
        data.push([j, i, cell.level === 'very_high' ? 5 : cell.level === 'high' ? 4 : cell.level === 'medium' ? 3 : cell.level === 'low' ? 2 : 1])
        colors.push(cell.color || '#d9d9d9')
      })
    })
    
    return {
      title: {
        text: '风险矩阵',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        position: 'top',
        formatter: (params: any) => {
          const level = ['极低', '低', '中', '高', '极高'][params.value[2] - 1]
          return `影响程度: ${params.value[0] + 1}<br/>可能性: ${params.value[1] + 1}<br/>风险等级: ${level}`
        }
      },
      grid: {
        height: '50%',
        top: '15%'
      },
      xAxis: {
        type: 'category',
        data: ['1', '2', '3', '4', '5'],
        position: 'top',
        name: '影响程度',
        nameLocation: 'middle',
        nameGap: 30,
        splitArea: {
          show: true
        }
      },
      yAxis: {
        type: 'category',
        data: ['5', '4', '3', '2', '1'],
        name: '可能性',
        nameLocation: 'middle',
        nameGap: 50,
        splitArea: {
          show: true
        }
      },
      visualMap: {
        min: 1,
        max: 5,
        calculable: true,
        orient: 'horizontal',
        left: 'center',
        bottom: '5%',
        inRange: {
          color: ['#73d13d', '#52c41a', '#faad14', '#ff4d4f', '#cf1322']
        }
      },
      series: [
        {
          name: '风险等级',
          type: 'heatmap',
          data: data,
          label: {
            show: true,
            formatter: (params: any) => {
              const level = ['极低', '低', '中', '高', '极高'][params.value[2] - 1]
              return level
            }
          },
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    }
  }

  // 风险分类柱状图配置
  const riskCategoryBarOption = () => {
    if (riskItems.length === 0) {
      return {
        title: {
          text: '风险分类统计',
          left: 'center',
          textStyle: { fontSize: 16, fontWeight: 'bold' }
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999'
          }
        }
      }
    }
    
    const categories = riskItems.map((r: any) => {
      // 处理枚举类型
      if (typeof r.category === 'object' && r.category?.value) {
        return r.category.value
      }
      return r.category || r.sub_category || '未分类'
    })
    const uniqueCategories = categories.filter((v: string, i: number, arr: string[]) => arr.indexOf(v) === i).slice(0, 10)
    
    const categoryCounts = riskItems.reduce((acc: any, r: any) => {
      let category = r.category
      if (typeof category === 'object' && category?.value) {
        category = category.value
      }
      category = category || r.sub_category || '未分类'
      acc[category] = (acc[category] || 0) + 1
      return acc
    }, {})
    
    return {
      title: {
        text: '风险分类统计',
        left: 'center',
        textStyle: {
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      xAxis: {
        type: 'category',
        data: uniqueCategories,
        axisLabel: {
          rotate: 45
        }
      },
      yAxis: {
        type: 'value',
        name: '风险项数量'
      },
      series: [
        {
          name: '风险项数量',
          type: 'bar',
          data: uniqueCategories.map((cat: string) => categoryCounts[cat] || 0),
          itemStyle: {
            color: (params: any) => {
              const colors = ['#ff4d4f', '#faad14', '#52c41a', '#1890ff', '#722ed1']
              return colors[params.dataIndex % colors.length]
            }
          }
        }
      ]
    }
  }

  const analysisColumns = [
    {
      title: '分析名称',
      dataIndex: 'analysis_name',
      key: 'analysis_name',
    },
    {
      title: '分析类型',
      dataIndex: 'analysis_type',
      key: 'analysis_type',
      render: (type: string) => {
        const typeMap: Record<string, string> = {
          comprehensive: '综合分析',
          trend: '趋势分析',
          compliance: '合规分析',
        }
        return typeMap[type] || type
      }
    },
    {
      title: '总体风险评分',
      dataIndex: 'overall_risk_score',
      key: 'overall_risk_score',
      render: (score: number) => score ? (
        <span style={{ fontWeight: 'bold', color: score > 0.7 ? '#cf1322' : score > 0.5 ? '#ff4d4f' : '#faad14' }}>
          {(score * 100).toFixed(1)}%
        </span>
      ) : '-',
    },
    {
      title: '总体风险等级',
      dataIndex: 'overall_risk_level',
      key: 'overall_risk_level',
      render: (level: string) => level ? (
        <Tag color={getRiskLevelColor(level)}>{getRiskLevelText(level)}</Tag>
      ) : '-',
    },
    {
      title: '分析时间',
      dataIndex: 'analyzed_at',
      key: 'analyzed_at',
      render: (date: string) => date ? new Date(date).toLocaleString('zh-CN') : '-',
    },
  ]

  const riskItemColumns = [
    {
      title: '评估项名称',
      dataIndex: 'item_name',
      key: 'item_name',
    },
    {
      title: '类别',
      dataIndex: 'category',
      key: 'category',
    },
    {
      title: '风险评分',
      dataIndex: 'risk_score',
      key: 'risk_score',
      render: (score: number) => score ? (
        <span style={{ fontWeight: 'bold' }}>{(score * 100).toFixed(1)}%</span>
      ) : '-',
    },
    {
      title: '风险等级',
      dataIndex: 'risk_level',
      key: 'risk_level',
      render: (level: string) => level ? (
        <Tag color={getRiskLevelColor(level)}>{getRiskLevelText(level)}</Tag>
      ) : '-',
    },
    {
      title: '可能性',
      dataIndex: 'possibility',
      key: 'possibility',
      render: (p: number) => p ? (p * 100).toFixed(1) + '%' : '-',
    },
    {
      title: '影响程度',
      dataIndex: 'impact',
      key: 'impact',
      render: (i: number) => i ? (i * 100).toFixed(1) + '%' : '-',
    },
  ]

  // 如果没有数据，显示提示
  if (!loading && analyses.length === 0 && riskItems.length === 0) {
    return (
      <div>
        <h1>风险分析</h1>
        <Card>
          <div style={{ textAlign: 'center', padding: '40px' }}>
            <p style={{ fontSize: '16px', color: '#999', marginBottom: '16px' }}>
              暂无风险分析数据
            </p>
            <p style={{ fontSize: '14px', color: '#999' }}>
              请先运行测试数据初始化脚本：<code>make init-full-test-data</code>
            </p>
            <p style={{ fontSize: '14px', color: '#999', marginTop: '8px' }}>
              或检查后端服务是否正常运行：<code>make check-services</code>
            </p>
          </div>
        </Card>
      </div>
    )
  }

  return (
    <div>
      <h1>风险分析</h1>
      <Spin spinning={loading}>
        {/* 风险统计卡片 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic title="风险项总数" value={riskStats.total} />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic 
                title="极高风险" 
                value={riskStats.veryHigh} 
                valueStyle={{ color: '#cf1322' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic 
                title="高风险" 
                value={riskStats.high} 
                valueStyle={{ color: '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic 
                title="中风险" 
                value={riskStats.medium} 
                valueStyle={{ color: '#faad14' }}
              />
            </Card>
          </Col>
        </Row>

        {/* 图表展示 */}
        {(analyses.length > 0 || riskItems.length > 0) && (
          <>
            <Row gutter={16} style={{ marginBottom: 24 }}>
              <Col span={12}>
                <Card>
                  <ReactECharts option={riskDistributionPieOption()} style={{ height: '400px' }} />
                </Card>
              </Col>
              <Col span={12}>
                <Card>
                  <ReactECharts option={riskTrendOption()} style={{ height: '400px' }} />
                </Card>
              </Col>
            </Row>

            <Row gutter={16} style={{ marginBottom: 24 }}>
              <Col span={12}>
                <Card>
                  <ReactECharts option={riskMatrixOption()} style={{ height: '400px' }} />
                </Card>
              </Col>
              <Col span={12}>
                <Card>
                  <ReactECharts option={riskCategoryBarOption()} style={{ height: '400px' }} />
                </Card>
              </Col>
            </Row>
          </>
        )}

        {/* 详细数据 */}
        <Tabs defaultActiveKey="1">
          <TabPane tab="风险分析列表" key="1">
            <Card>
              <Table 
                columns={analysisColumns} 
                dataSource={analyses} 
                rowKey="id"
                pagination={{ pageSize: 10 }}
              />
            </Card>
          </TabPane>
          <TabPane tab="风险评估项" key="2">
            <Card>
              <Table 
                columns={riskItemColumns} 
                dataSource={riskItems} 
                rowKey="id"
                pagination={{ pageSize: 10 }}
              />
            </Card>
          </TabPane>
        </Tabs>
      </Spin>
    </div>
  )
}

export default RiskAnalysis
