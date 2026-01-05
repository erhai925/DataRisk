import React, { useState, useEffect } from 'react'
import { Table, Card, DatePicker, Select, Input, Button, Tag, Space } from 'antd'
import { SearchOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker
const { Option } = Select

interface Log {
  id: number
  timestamp: string
  level: string
  module: string
  user: string
  action: string
  ip: string
  result: string
  details?: string
}

const LogManagement: React.FC = () => {
  const [logs, setLogs] = useState<Log[]>([])
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState({
    level: '',
    module: '',
    user: '',
    dateRange: null as any,
  })

  const fetchLogs = async () => {
    setLoading(true)
    try {
      // 模拟数据，实际应该从API获取
      const mockLogs: Log[] = [
        {
          id: 1,
          timestamp: new Date().toISOString(),
          level: 'INFO',
          module: '用户管理',
          user: 'admin',
          action: '登录',
          ip: '192.168.1.100',
          result: '成功',
        },
        {
          id: 2,
          timestamp: new Date(Date.now() - 3600000).toISOString(),
          level: 'WARN',
          module: '风险评估',
          user: 'user1',
          action: '创建评估',
          ip: '192.168.1.101',
          result: '失败',
          details: '权限不足',
        },
        {
          id: 3,
          timestamp: new Date(Date.now() - 7200000).toISOString(),
          level: 'ERROR',
          module: '数据资产',
          user: 'user2',
          action: '删除资产',
          ip: '192.168.1.102',
          result: '失败',
          details: '资产不存在',
        },
      ]
      setLogs(mockLogs)
    } catch (error: any) {
      console.error('获取日志失败:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchLogs()
  }, [])

  const getLevelColor = (level: string) => {
    const colorMap: Record<string, string> = {
      INFO: 'blue',
      WARN: 'orange',
      ERROR: 'red',
      DEBUG: 'default',
    }
    return colorMap[level] || 'default'
  }

  const columns: ColumnsType<Log> = [
    {
      title: '时间',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: 180,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm:ss'),
    },
    {
      title: '级别',
      dataIndex: 'level',
      key: 'level',
      width: 100,
      render: (level: string) => <Tag color={getLevelColor(level)}>{level}</Tag>,
    },
    {
      title: '模块',
      dataIndex: 'module',
      key: 'module',
      width: 120,
    },
    {
      title: '用户',
      dataIndex: 'user',
      key: 'user',
      width: 120,
    },
    {
      title: '操作',
      dataIndex: 'action',
      key: 'action',
      width: 150,
    },
    {
      title: 'IP地址',
      dataIndex: 'ip',
      key: 'ip',
      width: 150,
    },
    {
      title: '结果',
      dataIndex: 'result',
      key: 'result',
      width: 100,
      render: (result: string) => (
        <Tag color={result === '成功' ? 'green' : 'red'}>{result}</Tag>
      ),
    },
    {
      title: '详情',
      dataIndex: 'details',
      key: 'details',
      ellipsis: true,
    },
  ]

  return (
    <div>
      <h2>日志管理</h2>
      <Card style={{ marginBottom: 16 }}>
        <Space>
          <Select
            style={{ width: 120 }}
            placeholder="日志级别"
            allowClear
            value={filters.level}
            onChange={(value) => setFilters({ ...filters, level: value })}
          >
            <Option value="INFO">INFO</Option>
            <Option value="WARN">WARN</Option>
            <Option value="ERROR">ERROR</Option>
            <Option value="DEBUG">DEBUG</Option>
          </Select>
          <Select
            style={{ width: 150 }}
            placeholder="模块"
            allowClear
            value={filters.module}
            onChange={(value) => setFilters({ ...filters, module: value })}
          >
            <Option value="用户管理">用户管理</Option>
            <Option value="风险评估">风险评估</Option>
            <Option value="数据资产">数据资产</Option>
            <Option value="系统配置">系统配置</Option>
          </Select>
          <Input
            style={{ width: 150 }}
            placeholder="用户名"
            value={filters.user}
            onChange={(e) => setFilters({ ...filters, user: e.target.value })}
          />
          <RangePicker
            value={filters.dateRange}
            onChange={(dates) => setFilters({ ...filters, dateRange: dates })}
          />
          <Button type="primary" icon={<SearchOutlined />} onClick={fetchLogs}>
            查询
          </Button>
          <Button icon={<ReloadOutlined />} onClick={fetchLogs}>
            刷新
          </Button>
        </Space>
      </Card>
      <Table
        columns={columns}
        dataSource={logs}
        rowKey="id"
        loading={loading}
        pagination={{ pageSize: 20, showSizeChanger: true, showTotal: (total) => `共 ${total} 条` }}
        scroll={{ x: 1200 }}
      />
    </div>
  )
}

export default LogManagement

