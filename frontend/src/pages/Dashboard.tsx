import React, { useState, useEffect } from 'react'
import { Card, Row, Col, Statistic, Spin, Tabs, Select, Empty, Tag } from 'antd'
import { FileTextOutlined, WarningOutlined, CheckCircleOutlined, ClockCircleOutlined, DatabaseOutlined, SecurityScanOutlined } from '@ant-design/icons'
import { assessmentApi, riskItemApi, disposalApi, assetApi } from '../utils/api'
import AssessmentWorkflow from '../components/AssessmentWorkflow'
import ReactECharts from 'echarts-for-react'

const { TabPane } = Tabs
const { Option } = Select

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState({
    inProgress: 0,
    completed: 0,
    pendingRisks: 0,
    pendingTasks: 0,
  })
  const [assessments, setAssessments] = useState<any[]>([])
  const [selectedAssessment, setSelectedAssessment] = useState<any>(null)
  const [assets, setAssets] = useState<any[]>([])
  const [assetStats, setAssetStats] = useState({
    total: 0,
    byType: {} as Record<string, number>,
    bySensitivity: {} as Record<string, number>,
    byClassification: {} as Record<string, number>,
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const [assessmentsData, riskItems, tasks, assetsData] = await Promise.all([
        assessmentApi.list().catch(() => []),
        riskItemApi.list().catch(() => []),
        disposalApi.tasks.list().catch(() => []),
        assetApi.list().catch(() => []),
      ])
      
      setAssessments(assessmentsData || [])
      
      // 默认选择第一个进行中的评估，如果没有则选择第一个评估
      const inProgressAssessments = assessmentsData.filter((a: any) => a.status === 'in_progress' || a.status === 'preparing')
      if (inProgressAssessments.length > 0) {
        setSelectedAssessment(inProgressAssessments[0])
      } else if (assessmentsData.length > 0) {
        setSelectedAssessment(assessmentsData[0])
      }
      
      const inProgress = assessmentsData.filter((a: any) => a.status === 'in_progress').length
      const completed = assessmentsData.filter((a: any) => a.status === 'completed').length
      const pendingRisks = riskItems.filter((r: any) => 
        r.risk_level === 'high' || r.risk_level === 'very_high'
      ).length
      const pendingTasks = tasks.filter((t: any) => 
        t.status === 'pending' || t.status === 'in_progress'
      ).length
      
      setStats({
        inProgress,
        completed,
        pendingRisks,
        pendingTasks,
      })
      
      // 处理数据资产统计
      setAssets(assetsData || [])
      const assetList = assetsData || []
      const byType: Record<string, number> = {}
      const bySensitivity: Record<string, number> = {}
      const byClassification: Record<string, number> = {}
      
      // 资产类型中文映射
      const assetTypeMap: Record<string, string> = {
        'database': '数据库',
        'big_data_platform': '大数据平台',
        'cloud_storage': '云存储',
        'office_terminal': '办公终端',
        'mobile_device': '移动设备',
        'storage_medium': '存储介质',
      }
      
      assetList.forEach((asset: any) => {
        // 按类型统计（转换为中文）
        let type = asset.asset_type || '未知'
        if (assetTypeMap[type]) {
          type = assetTypeMap[type]
        }
        byType[type] = (byType[type] || 0) + 1
        
        // 按敏感级别统计
        const sensitivity = asset.sensitivity_level || '未知'
        bySensitivity[sensitivity] = (bySensitivity[sensitivity] || 0) + 1
        
        // 按分类统计
        const classification = asset.classification || '未知'
        byClassification[classification] = (byClassification[classification] || 0) + 1
      })
      
      setAssetStats({
        total: assetList.length,
        byType,
        bySensitivity,
        byClassification,
      })
    } catch (error) {
      console.error('加载统计数据失败:', error)
    } finally {
      setLoading(false)
    }
  }
  
  // 数据资产类型分布图表配置
  const assetTypeChartOption = () => {
    const data = Object.entries(assetStats.byType).map(([name, value]) => ({
      name,
      value,
    }))
    
    if (data.length === 0) {
      return {
        title: {
          text: '数据资产类型分布',
          left: 'center',
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999',
          },
        },
      }
    }
    
    return {
      title: {
        text: '数据资产类型分布',
        left: 'center',
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)',
      },
      legend: {
        orient: 'vertical',
        left: 'left',
      },
      series: [
        {
          name: '资产类型',
          type: 'pie',
          radius: '50%',
          data,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)',
            },
          },
        },
      ],
    }
  }
  
  // 数据资产敏感级别分布图表配置
  const assetSensitivityChartOption = () => {
    const data = Object.entries(assetStats.bySensitivity).map(([name, value]) => ({
      name,
      value,
    }))
    
    if (data.length === 0) {
      return {
        title: {
          text: '数据资产敏感级别分布',
          left: 'center',
        },
        graphic: {
          type: 'text',
          left: 'center',
          top: 'middle',
          style: {
            text: '暂无数据',
            fontSize: 16,
            fill: '#999',
          },
        },
      }
    }
    
    // 根据敏感级别设置颜色
    const colorMap: Record<string, string> = {
      '极高': '#cf1322',
      '高': '#ff4d4f',
      '中': '#faad14',
      '低': '#52c41a',
      '极低': '#73d13d',
    }
    
    return {
      title: {
        text: '数据资产敏感级别分布',
        left: 'center',
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)',
      },
      legend: {
        orient: 'vertical',
        left: 'left',
      },
      series: [
        {
          name: '敏感级别',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2,
          },
          label: {
            show: true,
            formatter: '{b}\n{d}%',
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 16,
              fontWeight: 'bold',
            },
          },
          data: data.map(item => ({
            ...item,
            itemStyle: {
              color: colorMap[item.name] || '#d9d9d9',
            },
          })),
        },
      ],
    }
  }

  return (
    <div>
      <h1>工作台</h1>
      <Spin spinning={loading}>
        <Row gutter={16} style={{ marginTop: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="进行中评估"
                value={stats.inProgress}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="待处置风险"
                value={stats.pendingRisks}
                prefix={<WarningOutlined />}
                valueStyle={{ color: '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="已完成评估"
                value={stats.completed}
                prefix={<CheckCircleOutlined />}
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="待审核任务"
                value={stats.pendingTasks}
                prefix={<ClockCircleOutlined />}
                valueStyle={{ color: '#faad14' }}
              />
            </Card>
          </Col>
        </Row>

        {/* 数据资产安全态势 */}
        <Card style={{ marginTop: 24 }}>
          <h2 style={{ margin: 0, marginBottom: 24 }}>
            <DatabaseOutlined style={{ marginRight: 8 }} />
            数据资产安全态势
          </h2>
          <Row gutter={16}>
            <Col span={6}>
              <Card>
                <Statistic
                  title="数据资产总数"
                  value={assetStats.total}
                  prefix={<DatabaseOutlined />}
                  valueStyle={{ color: '#1890ff' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="高敏感资产"
                  value={assetStats.bySensitivity['高'] || 0}
                  prefix={<SecurityScanOutlined />}
                  valueStyle={{ color: '#ff4d4f' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="极高敏感资产"
                  value={assetStats.bySensitivity['极高'] || 0}
                  prefix={<WarningOutlined />}
                  valueStyle={{ color: '#cf1322' }}
                />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic
                  title="资产类型数"
                  value={Object.keys(assetStats.byType).length}
                  prefix={<FileTextOutlined />}
                  valueStyle={{ color: '#52c41a' }}
                />
              </Card>
            </Col>
          </Row>
          
          <Row gutter={16} style={{ marginTop: 24 }}>
            <Col span={12}>
              <Card>
                <ReactECharts 
                  option={assetTypeChartOption()} 
                  style={{ height: '300px' }} 
                />
              </Card>
            </Col>
            <Col span={12}>
              <Card>
                <ReactECharts 
                  option={assetSensitivityChartOption()} 
                  style={{ height: '300px' }} 
                />
              </Card>
            </Col>
          </Row>
          
          {/* 资产分类统计 */}
          {Object.keys(assetStats.byClassification).length > 0 && (
            <Card style={{ marginTop: 16 }}>
              <h3 style={{ marginBottom: 16 }}>数据分类统计</h3>
              <div>
                {Object.entries(assetStats.byClassification).map(([classification, count]) => (
                  <Tag key={classification} color="blue" style={{ marginBottom: 8, fontSize: 14, padding: '4px 12px' }}>
                    {classification}: {count}
                  </Tag>
                ))}
              </div>
            </Card>
          )}
        </Card>

        {/* 评估工作流程图 */}
        <Card style={{ marginTop: 24 }}>
          <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 style={{ margin: 0 }}>评估工作流程</h2>
            {assessments.length > 0 && (
              <Select
                style={{ width: 300 }}
                placeholder="选择评估项目"
                value={selectedAssessment?.id}
                onChange={(value) => {
                  const assessment = assessments.find(a => a.id === value)
                  setSelectedAssessment(assessment)
                }}
              >
                {assessments.map((assessment: any) => (
                  <Option key={assessment.id} value={assessment.id}>
                    {assessment.code} - {assessment.name}
                  </Option>
                ))}
              </Select>
            )}
          </div>
          {selectedAssessment ? (
            <AssessmentWorkflow assessment={selectedAssessment} />
          ) : (
            <Empty description="暂无评估项目" />
          )}
        </Card>
      </Spin>
    </div>
  )
}

export default Dashboard

