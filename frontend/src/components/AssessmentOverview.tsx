import React, { useMemo } from 'react'
import { Card, Row, Col, Statistic, Empty, Tag } from 'antd'
import { FileTextOutlined, CheckCircleOutlined, ClockCircleOutlined, PlayCircleOutlined, StopOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'

interface AssessmentOverviewProps {
  assessments: any[]
  targets: any[]
}

const AssessmentOverview: React.FC<AssessmentOverviewProps> = ({ assessments, targets }) => {
  // 计算统计信息
  const stats = useMemo(() => {
    const statusStats = {
      draft: 0,
      preparing: 0,
      in_progress: 0,
      completed: 0,
      cancelled: 0,
    }

    const targetStats: Record<number, number> = {}
    const monthlyStats: Record<string, number> = {}
    let inProgressCount = 0
    let completedCount = 0

    assessments.forEach((assessment) => {
      // 按状态统计
      const status = assessment.status || 'draft'
      if (status in statusStats) {
        statusStats[status as keyof typeof statusStats]++
      }

      // 按目标统计
      if (assessment.target_id) {
        targetStats[assessment.target_id] = (targetStats[assessment.target_id] || 0) + 1
      }

      // 按月份统计（根据开始时间）
      if (assessment.start_date) {
        const month = dayjs(assessment.start_date).format('YYYY-MM')
        monthlyStats[month] = (monthlyStats[month] || 0) + 1
      }

      // 统计进行中和已完成
      if (status === 'in_progress') {
        inProgressCount++
      } else if (status === 'completed') {
        completedCount++
      }
    })

    return {
      total: assessments.length,
      status: statusStats,
      byTarget: targetStats,
      monthly: monthlyStats,
      inProgress: inProgressCount,
      completed: completedCount,
    }
  }, [assessments])

  // 评估状态分布饼图
  const statusChartOption = useMemo(() => {
    const statusMap: Record<string, string> = {
      draft: '草稿',
      preparing: '准备中',
      in_progress: '进行中',
      completed: '已完成',
      cancelled: '已取消',
    }

    const data = Object.entries(stats.status)
      .filter(([_, value]) => value > 0)
      .map(([key, value]) => ({
        name: statusMap[key] || key,
        value,
      }))

    if (data.length === 0) return null

    const colorMap: Record<string, string> = {
      '草稿': '#d9d9d9',
      '准备中': '#1890ff',
      '进行中': '#faad14',
      '已完成': '#52c41a',
      '已取消': '#ff4d4f',
    }

    return {
      title: {
        text: '评估状态分布',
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
          name: '评估状态',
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
          data: data.map((item) => ({
            ...item,
            itemStyle: {
              color: colorMap[item.name] || '#d9d9d9',
            },
          })),
        },
      ],
    }
  }, [stats.status])

  // 评估时间趋势图
  const monthlyChartOption = useMemo(() => {
    const sortedMonths = Object.keys(stats.monthly).sort()
    const data = sortedMonths.map((month) => stats.monthly[month])

    if (data.length === 0) return null

    return {
      title: {
        text: '评估创建趋势',
        left: 'center',
        textStyle: {
          fontSize: 14,
          fontWeight: 'bold',
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
        },
      },
      xAxis: {
        type: 'category',
        data: sortedMonths,
        axisLabel: {
          rotate: 45,
        },
      },
      yAxis: {
        type: 'value',
      },
      series: [
        {
          name: '评估数量',
          type: 'line',
          data,
          smooth: true,
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
                { offset: 1, color: 'rgba(24, 144, 255, 0.1)' },
              ],
            },
          },
          itemStyle: {
            color: '#1890ff',
          },
          label: {
            show: true,
            position: 'top',
          },
        },
      ],
    }
  }, [stats.monthly])

  // 评估目标分布
  const targetChartOption = useMemo(() => {
    if (targets.length === 0 || Object.keys(stats.byTarget).length === 0) return null

    const targetMap = new Map(targets.map((t) => [t.id, t.name]))
    const data = Object.entries(stats.byTarget)
      .map(([targetId, count]) => ({
        name: targetMap.get(Number(targetId)) || `目标${targetId}`,
        value: count,
      }))
      .sort((a, b) => b.value - a.value)
      .slice(0, 10) // 只显示前10个

    if (data.length === 0) return null

    return {
      title: {
        text: '评估目标分布',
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
        type: 'value',
      },
      yAxis: {
        type: 'category',
        data: data.map((item) => item.name),
        axisLabel: {
          interval: 0,
          formatter: (value: string) => {
            if (value.length > 10) {
              return value.substring(0, 10) + '...'
            }
            return value
          },
        },
      },
      series: [
        {
          name: '评估数量',
          type: 'bar',
          data: data.map((item) => item.value),
          itemStyle: {
            color: '#1890ff',
          },
          label: {
            show: true,
            position: 'right',
          },
        },
      ],
    }
  }, [stats.byTarget, targets])

  // 评估进度统计（按状态）
  const progressChartOption = useMemo(() => {
    const statusMap: Record<string, string> = {
      draft: '草稿',
      preparing: '准备中',
      in_progress: '进行中',
      completed: '已完成',
      cancelled: '已取消',
    }

    const data = Object.entries(stats.status)
      .filter(([_, value]) => value > 0)
      .map(([key, value]) => ({
        name: statusMap[key] || key,
        value,
      }))

    if (data.length === 0) return null

    const colorMap: Record<string, string> = {
      '草稿': '#d9d9d9',
      '准备中': '#1890ff',
      '进行中': '#faad14',
      '已完成': '#52c41a',
      '已取消': '#ff4d4f',
    }

    return {
      title: {
        text: '评估进度统计',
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
        data: data.map((item) => item.name),
      },
      yAxis: {
        type: 'value',
      },
      series: [
        {
          name: '数量',
          type: 'bar',
          data: data.map((item) => ({
            value: item.value,
            itemStyle: {
              color: colorMap[item.name] || '#d9d9d9',
            },
          })),
          label: {
            show: true,
            position: 'top',
          },
        },
      ],
    }
  }, [stats.status])

  if (assessments.length === 0) {
    return (
      <Card>
        <Empty description="暂无评估数据" />
      </Card>
    )
  }

  return (
    <Card 
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <FileTextOutlined style={{ fontSize: 20, color: '#1890ff' }} />
          <span>评估管理概览</span>
        </div>
      } 
      style={{ marginBottom: 24 }}
    >
      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Statistic 
            title="评估总数" 
            value={stats.total} 
            prefix={<FileTextOutlined />}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="进行中" 
            value={stats.inProgress} 
            prefix={<PlayCircleOutlined />}
            valueStyle={{ color: '#faad14' }}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="已完成" 
            value={stats.completed} 
            prefix={<CheckCircleOutlined />}
            valueStyle={{ color: '#52c41a' }}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="草稿" 
            value={stats.status.draft} 
            prefix={<ClockCircleOutlined />}
            valueStyle={{ color: '#d9d9d9' }}
          />
        </Col>
      </Row>

      {/* 图表展示 */}
      <Row gutter={16}>
        {statusChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={statusChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
        {progressChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={progressChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
      </Row>

      <Row gutter={16} style={{ marginTop: 16 }}>
        {monthlyChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={monthlyChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
        {targetChartOption && (
          <Col span={12}>
            <Card>
              <ReactECharts 
                option={targetChartOption} 
                style={{ height: '300px' }} 
              />
            </Card>
          </Col>
        )}
      </Row>
    </Card>
  )
}

export default AssessmentOverview

