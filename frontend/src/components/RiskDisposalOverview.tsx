import React, { useMemo } from 'react'
import { Card, Row, Col, Statistic, Empty } from 'antd'
import { WarningOutlined, CheckCircleOutlined, ClockCircleOutlined, DollarOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

interface RiskDisposalOverviewProps {
  suggestions: any[]
  tasks: any[]
}

const RiskDisposalOverview: React.FC<RiskDisposalOverviewProps> = ({ suggestions, tasks }) => {
  // 计算统计信息
  const stats = useMemo(() => {
    const suggestionStats = {
      total: suggestions.length,
      byType: {} as Record<string, number>,
      byPriority: {
        high: 0,
        medium: 0,
        low: 0,
      },
      totalCost: 0,
      totalTime: 0,
    }

    suggestions.forEach((suggestion) => {
      // 按类型统计
      const type = suggestion.suggestion_type || '其他'
      suggestionStats.byType[type] = (suggestionStats.byType[type] || 0) + 1

      // 按优先级统计
      const priority = suggestion.priority || 'low'
      if (priority === 'high') suggestionStats.byPriority.high++
      else if (priority === 'medium') suggestionStats.byPriority.medium++
      else suggestionStats.byPriority.low++

      // 累计成本和时间
      if (suggestion.estimated_cost) {
        suggestionStats.totalCost += suggestion.estimated_cost
      }
      if (suggestion.estimated_time) {
        suggestionStats.totalTime += suggestion.estimated_time
      }
    })

    const taskStats = {
      total: tasks.length,
      byStatus: {
        pending: 0,
        assigned: 0,
        in_progress: 0,
        completed: 0,
        verified: 0,
        rejected: 0,
      },
      byPriority: {
        high: 0,
        medium: 0,
        low: 0,
      },
      overdue: 0,
    }

    tasks.forEach((task) => {
      // 按状态统计
      const status = task.status || 'pending'
      if (status in taskStats.byStatus) {
        taskStats.byStatus[status as keyof typeof taskStats.byStatus]++
      }

      // 按优先级统计
      const priority = task.priority || 'low'
      if (priority === 'high') taskStats.byPriority.high++
      else if (priority === 'medium') taskStats.byPriority.medium++
      else taskStats.byPriority.low++

      // 检查是否逾期
      if (task.due_date && task.status !== 'completed' && task.status !== 'verified') {
        const dueDate = new Date(task.due_date)
        if (dueDate < new Date()) {
          taskStats.overdue++
        }
      }
    })

    return { suggestions: suggestionStats, tasks: taskStats }
  }, [suggestions, tasks])

  // 处置建议类型分布饼图
  const suggestionTypeChartOption = useMemo(() => {
    const data = Object.entries(stats.suggestions.byType).map(([name, value]) => ({
      name,
      value,
    }))

    if (data.length === 0) return null

    return {
      title: {
        text: '处置建议类型分布',
        left: 'center',
        textStyle: {
          fontSize: 14,
          fontWeight: 'bold',
        },
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)',
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        top: 'middle',
      },
      series: [
        {
          name: '处置建议',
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
            formatter: '{b}: {c}',
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 14,
              fontWeight: 'bold',
            },
          },
          data,
        },
      ],
    }
  }, [stats.suggestions.byType])

  // 处置建议优先级分布柱状图
  const suggestionPriorityChartOption = useMemo(() => {
    const data = [
      stats.suggestions.byPriority.high,
      stats.suggestions.byPriority.medium,
      stats.suggestions.byPriority.low,
    ]

    if (data.every((v) => v === 0)) return null

    return {
      title: {
        text: '处置建议优先级分布',
        left: 'center',
        textStyle: {
          fontSize: 14,
          fontWeight: 'bold',
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow',
        },
      },
      xAxis: {
        type: 'category',
        data: ['高', '中', '低'],
      },
      yAxis: {
        type: 'value',
      },
      series: [
        {
          name: '数量',
          type: 'bar',
          data: data.map((value, index) => ({
            value,
            itemStyle: {
              color: index === 0 ? '#ff4d4f' : index === 1 ? '#faad14' : '#52c41a',
            },
          })),
          label: {
            show: true,
            position: 'top',
          },
        },
      ],
    }
  }, [stats.suggestions.byPriority])

  // 整改任务状态分布饼图
  const taskStatusChartOption = useMemo(() => {
    const statusMap: Record<string, string> = {
      pending: '待处理',
      assigned: '已分配',
      in_progress: '进行中',
      completed: '已完成',
      verified: '已审核',
      rejected: '已拒绝',
    }

    const data = Object.entries(stats.tasks.byStatus)
      .filter(([_, value]) => value > 0)
      .map(([key, value]) => ({
        name: statusMap[key] || key,
        value,
      }))

    if (data.length === 0) return null

    return {
      title: {
        text: '整改任务状态分布',
        left: 'center',
        textStyle: {
          fontSize: 14,
          fontWeight: 'bold',
        },
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)',
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        top: 'middle',
      },
      series: [
        {
          name: '任务状态',
          type: 'pie',
          radius: '60%',
          data,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)',
            },
          },
          label: {
            show: true,
            formatter: '{b}: {c}',
          },
        },
      ],
    }
  }, [stats.tasks.byStatus])

  // 整改任务优先级分布
  const taskPriorityChartOption = useMemo(() => {
    const data = [
      stats.tasks.byPriority.high,
      stats.tasks.byPriority.medium,
      stats.tasks.byPriority.low,
    ]

    if (data.every((v) => v === 0)) return null

    return {
      title: {
        text: '整改任务优先级分布',
        left: 'center',
        textStyle: {
          fontSize: 14,
          fontWeight: 'bold',
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow',
        },
      },
      xAxis: {
        type: 'category',
        data: ['高', '中', '低'],
      },
      yAxis: {
        type: 'value',
      },
      series: [
        {
          name: '数量',
          type: 'bar',
          data: data.map((value, index) => ({
            value,
            itemStyle: {
              color: index === 0 ? '#ff4d4f' : index === 1 ? '#faad14' : '#52c41a',
            },
          })),
          label: {
            show: true,
            position: 'top',
          },
        },
      ],
    }
  }, [stats.tasks.byPriority])

  if (suggestions.length === 0 && tasks.length === 0) {
    return (
      <Card>
        <Empty description="暂无风险处置数据" />
      </Card>
    )
  }

  return (
    <Card 
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <WarningOutlined style={{ fontSize: 20, color: '#ff4d4f' }} />
          <span>风险处置概览</span>
        </div>
      } 
      style={{ marginBottom: 24 }}
    >
      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Statistic 
            title="处置建议总数" 
            value={stats.suggestions.total} 
            prefix={<WarningOutlined />}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="整改任务总数" 
            value={stats.tasks.total} 
            prefix={<CheckCircleOutlined />}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="已完成任务" 
            value={stats.tasks.byStatus.completed + stats.tasks.byStatus.verified} 
            prefix={<CheckCircleOutlined />}
            valueStyle={{ color: '#52c41a' }}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="逾期任务" 
            value={stats.tasks.overdue} 
            prefix={<ClockCircleOutlined />}
            valueStyle={{ color: stats.tasks.overdue > 0 ? '#ff4d4f' : '#52c41a' }}
          />
        </Col>
      </Row>

      {stats.suggestions.totalCost > 0 && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Statistic 
              title="预估总成本" 
              value={stats.suggestions.totalCost} 
              prefix={<DollarOutlined />}
              precision={2}
              suffix="元"
            />
          </Col>
          <Col span={12}>
            <Statistic 
              title="预估总时间" 
              value={stats.suggestions.totalTime} 
              suffix="天"
            />
          </Col>
        </Row>
      )}

      {/* 图表展示 */}
      <Row gutter={16}>
        {suggestionTypeChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={suggestionTypeChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
        {suggestionPriorityChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={suggestionPriorityChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
      </Row>

      <Row gutter={16} style={{ marginTop: 16 }}>
        {taskStatusChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={taskStatusChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
        {taskPriorityChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={taskPriorityChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
      </Row>
    </Card>
  )
}

export default RiskDisposalOverview






