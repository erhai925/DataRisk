import React, { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { Card, Tabs, Descriptions, Tag, Spin, message, Table } from 'antd'
import { assessmentApi, riskItemApi, riskAnalysisApi, disposalApi } from '../../utils/api'

const AssessmentDetail: React.FC = () => {
  const { id } = useParams()
  const [assessment, setAssessment] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (id) {
      loadData()
    }
  }, [id])

  const loadData = async () => {
    if (!id) return
    setLoading(true)
    try {
      const data = await assessmentApi.get(Number(id))
      setAssessment(data)
    } catch (error: any) {
      console.error('加载评估详情失败:', error)
      message.error('加载评估详情失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const getStatusTag = (status: string) => {
    const colorMap: Record<string, string> = {
      draft: 'default',
      preparing: 'processing',
      in_progress: 'processing',
      completed: 'success',
      cancelled: 'error',
    }
    const statusText: Record<string, string> = {
      draft: '草稿',
      preparing: '准备中',
      in_progress: '进行中',
      completed: '已完成',
      cancelled: '已取消',
    }
    return <Tag color={colorMap[status]}>{statusText[status] || status}</Tag>
  }

  const tabItems = [
    {
      key: 'basic',
      label: '基本信息',
      children: assessment ? (
        <Descriptions bordered column={2}>
          <Descriptions.Item label="评估编号">{assessment.code}</Descriptions.Item>
          <Descriptions.Item label="评估名称">{assessment.name}</Descriptions.Item>
          <Descriptions.Item label="状态">{getStatusTag(assessment.status)}</Descriptions.Item>
          <Descriptions.Item label="开始时间">
            {assessment.start_date ? new Date(assessment.start_date).toLocaleString('zh-CN') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="结束时间">
            {assessment.end_date ? new Date(assessment.end_date).toLocaleString('zh-CN') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>
            {assessment.description || '-'}
          </Descriptions.Item>
        </Descriptions>
      ) : null,
    },
    {
      key: 'scope',
      label: '评估范围',
      children: <div>评估范围内容（待实现）</div>,
    },
    {
      key: 'team',
      label: '评估团队',
      children: <div>评估团队内容（待实现）</div>,
    },
    {
      key: 'plan',
      label: '评估方案',
      children: <div>评估方案内容（待实现）</div>,
    },
    {
      key: 'risk',
      label: '风险评估',
      children: <div>风险评估内容（待实现）</div>,
    },
  ]

  return (
    <div>
      <h1>评估详情</h1>
      <Spin spinning={loading}>
        {assessment && (
          <Card>
            <Tabs items={tabItems} />
          </Card>
        )}
      </Spin>
    </div>
  )
}

export default AssessmentDetail

