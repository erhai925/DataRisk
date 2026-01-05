import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Table, Tag, Button, Space, Spin, message, Dropdown } from 'antd'
import { DownloadOutlined, EyeOutlined, DownOutlined } from '@ant-design/icons'
import { reportApi } from '../../utils/api'
import type { MenuProps } from 'antd'

const ReportList: React.FC = () => {
  const navigate = useNavigate()
  const [data, setData] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const reports = await reportApi.list()
      setData(reports || [])
    } catch (error: any) {
      console.error('加载报告列表失败:', error)
      message.error('加载报告列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async (record: any, format: string = 'pdf') => {
    try {
      const API_BASE = 'http://localhost:8000'
      const token = localStorage.getItem('token')
      const url = `${API_BASE}/api/report/reports/${record.id}/download?format=${format}`
      
      const response = await fetch(url, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        const errorText = await response.text()
        let errorMessage = '下载失败'
        try {
          const errorJson = JSON.parse(errorText)
          errorMessage = errorJson.detail || errorMessage
        } catch {
          errorMessage = errorText || errorMessage
        }
        throw new Error(errorMessage)
      }

      const blob = await response.blob()
      const downloadUrl = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = downloadUrl
      
      // 根据格式设置文件扩展名
      const extMap: Record<string, string> = {
        'pdf': 'pdf',
        'word': 'docx',
        'docx': 'docx',
        'md': 'md',
        'markdown': 'md',
      }
      const ext = extMap[format.toLowerCase()] || format
      a.download = `${record.report_name}.${ext}`
      
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(downloadUrl)
      document.body.removeChild(a)
      message.success('下载成功')
    } catch (error: any) {
      console.error('下载报告失败:', error)
      message.error('下载报告失败: ' + (error.message || '未知错误'))
    }
  }

  const columns = [
    {
      title: '报告编号',
      dataIndex: 'report_code',
      key: 'report_code',
    },
    {
      title: '报告名称',
      dataIndex: 'report_name',
      key: 'report_name',
    },
    {
      title: '报告类型',
      dataIndex: 'report_type',
      key: 'report_type',
      render: (type: string) => {
        const typeMap: Record<string, string> = {
          assessment_report: '评估报告',
          risk_analysis_report: '风险分析报告',
          compliance_report: '合规报告',
          disposal_report: '处置报告',
        }
        return typeMap[type] || type
      },
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const colorMap: Record<string, string> = {
          draft: 'default',
          generating: 'processing',
          completed: 'success',
          published: 'success',
        }
        const statusText: Record<string, string> = {
          draft: '草稿',
          generating: '生成中',
          completed: '已完成',
          published: '已发布',
        }
        return <Tag color={colorMap[status]}>{statusText[status] || status}</Tag>
      },
    },
    {
      title: '生成时间',
      dataIndex: 'generated_at',
      key: 'generated_at',
      render: (date: string) => date ? new Date(date).toLocaleString('zh-CN') : '-',
    },
    {
      title: '发布时间',
      dataIndex: 'published_at',
      key: 'published_at',
      render: (date: string) => date ? new Date(date).toLocaleString('zh-CN') : '-',
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space size="middle">
          <a onClick={() => navigate(`/reports/${record.id}`)}>
            <EyeOutlined /> 查看
          </a>
          {record.status === 'published' && (
            <Dropdown 
              menu={{
                items: [
                  {
                    key: 'pdf',
                    label: 'PDF 格式',
                    onClick: async () => {
                      await handleDownload(record, 'pdf')
                    },
                  },
                  {
                    key: 'word',
                    label: 'Word 格式',
                    onClick: async () => {
                      await handleDownload(record, 'word')
                    },
                  },
                  {
                    key: 'md',
                    label: 'Markdown 格式',
                    onClick: async () => {
                      await handleDownload(record, 'md')
                    },
                  },
                ],
              }}
              trigger={['click']}
            >
              <a>
                <DownloadOutlined /> 下载 <DownOutlined />
              </a>
            </Dropdown>
          )}
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <h1>报告管理</h1>
        <Button type="primary">生成报告</Button>
      </div>
      <Spin spinning={loading}>
        <Table columns={columns} dataSource={data} rowKey="id" />
      </Spin>
    </div>
  )
}

export default ReportList

