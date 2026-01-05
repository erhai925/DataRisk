import React, { useState, useEffect } from 'react'
import { Table, Tag, Card, Tabs, Spin, message } from 'antd'
import { disposalApi } from '../utils/api'
import RiskDisposalOverview from '../components/RiskDisposalOverview'

const RiskDisposal: React.FC = () => {
  const [suggestions, setSuggestions] = useState<any[]>([])
  const [tasks, setTasks] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const [suggestionsData, tasksData] = await Promise.all([
        disposalApi.suggestions.list().catch(() => []),
        disposalApi.tasks.list().catch(() => []),
      ])
      setSuggestions(suggestionsData || [])
      setTasks(tasksData || [])
    } catch (error: any) {
      console.error('加载数据失败:', error)
      message.error('加载数据失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const getPriorityColor = (priority: string) => {
    const colorMap: Record<string, string> = {
      high: 'red',
      medium: 'orange',
      low: 'green',
    }
    return colorMap[priority] || 'default'
  }

  const getStatusColor = (status: string) => {
    const colorMap: Record<string, string> = {
      pending: 'default',
      assigned: 'processing',
      in_progress: 'processing',
      completed: 'success',
      verified: 'success',
      rejected: 'error',
    }
    return colorMap[status] || 'default'
  }

  const getStatusText = (status: string) => {
    const textMap: Record<string, string> = {
      pending: '待处理',
      assigned: '已分配',
      in_progress: '进行中',
      completed: '已完成',
      verified: '已审核',
      rejected: '已拒绝',
    }
    return textMap[status] || status
  }

  const suggestionColumns = [
    {
      title: '建议代码',
      dataIndex: 'suggestion_code',
      key: 'suggestion_code',
    },
    {
      title: '建议名称',
      dataIndex: 'suggestion_name',
      key: 'suggestion_name',
    },
    {
      title: '建议类型',
      dataIndex: 'suggestion_type',
      key: 'suggestion_type',
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: string) => (
        <Tag color={getPriorityColor(priority)}>
          {priority === 'high' ? '高' : priority === 'medium' ? '中' : '低'}
        </Tag>
      ),
    },
    {
      title: '预估成本',
      dataIndex: 'estimated_cost',
      key: 'estimated_cost',
      render: (cost: number) => cost ? `¥${cost.toLocaleString()}` : '-',
    },
    {
      title: '预估时间',
      dataIndex: 'estimated_time',
      key: 'estimated_time',
      render: (time: number) => time ? `${time} 天` : '-',
    },
  ]

  const taskColumns = [
    {
      title: '任务编号',
      dataIndex: 'task_code',
      key: 'task_code',
    },
    {
      title: '任务名称',
      dataIndex: 'task_name',
      key: 'task_name',
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: string) => (
        <Tag color={getPriorityColor(priority)}>
          {priority === 'high' ? '高' : priority === 'medium' ? '中' : '低'}
        </Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={getStatusColor(status)}>{getStatusText(status)}</Tag>
      ),
    },
    {
      title: '截止时间',
      dataIndex: 'due_date',
      key: 'due_date',
      render: (date: string) => date ? new Date(date).toLocaleDateString('zh-CN') : '-',
    },
  ]

  const tabItems = [
    {
      key: 'suggestions',
      label: '处置建议',
      children: (
        <Table 
          columns={suggestionColumns} 
          dataSource={suggestions} 
          rowKey="id"
          pagination={{ pageSize: 10 }}
        />
      ),
    },
    {
      key: 'tasks',
      label: '整改任务',
      children: (
        <Table 
          columns={taskColumns} 
          dataSource={tasks} 
          rowKey="id"
          pagination={{ pageSize: 10 }}
        />
      ),
    },
  ]

  return (
    <div>
      <h1>风险处置</h1>
      <Spin spinning={loading}>
        {/* 风险处置概览 - 第一项内容 */}
        <RiskDisposalOverview suggestions={suggestions} tasks={tasks} />
        
        {/* 详细数据 */}
        <Card>
          <Tabs items={tabItems} />
        </Card>
      </Spin>
    </div>
  )
}

export default RiskDisposal


