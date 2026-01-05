import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Spin, message, Button, Space, Modal, Dropdown } from 'antd'
import { ArrowLeftOutlined, DownloadOutlined, EyeOutlined, DownOutlined } from '@ant-design/icons'
import { reportApi } from '../../utils/api'
import type { MenuProps } from 'antd'

const ReportDetail: React.FC = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [previewVisible, setPreviewVisible] = useState(false)

  useEffect(() => {
    if (id) {
      loadData()
    }
  }, [id])

  const loadData = async () => {
    if (!id) return
    setLoading(true)
    try {
      const data = await reportApi.get(Number(id))
      setReport(data)
    } catch (error: any) {
      console.error('加载报告详情失败:', error)
      message.error('加载报告详情失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async (format: string = 'pdf') => {
    if (!report) return
    try {
      const API_BASE = 'http://localhost:8000'
      const token = localStorage.getItem('token')
      const url = `${API_BASE}/api/report/reports/${report.id}/download?format=${format}`
      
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
      a.download = `${report.report_name}.${ext}`
      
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
  
  const downloadMenuItems: MenuProps['items'] = [
    {
      key: 'pdf',
      label: 'PDF 格式',
      onClick: () => handleDownload('pdf'),
    },
    {
      key: 'word',
      label: 'Word 格式',
      onClick: () => handleDownload('word'),
    },
    {
      key: 'md',
      label: 'Markdown 格式',
      onClick: () => handleDownload('md'),
    },
  ]

  const handlePreview = () => {
    setPreviewVisible(true)
  }

  const getStatusTag = (status: string) => {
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
  }

  const getReportTypeText = (type: string) => {
    const typeMap: Record<string, string> = {
      assessment_report: '评估报告',
      risk_analysis_report: '风险分析报告',
      compliance_report: '合规报告',
      disposal_report: '处置报告',
    }
    return typeMap[type] || type
  }

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Button 
          icon={<ArrowLeftOutlined />} 
          onClick={() => navigate('/reports')}
          style={{ marginBottom: 16 }}
        >
          返回列表
        </Button>
      </div>
      <h1>报告详情</h1>
      <Spin spinning={loading}>
        {report && (
          <Card>
            <div style={{ marginBottom: 16, textAlign: 'right' }}>
              <Space>
                {report.report_content && (
                  <Button icon={<EyeOutlined />} onClick={handlePreview}>
                    预览内容
                  </Button>
                )}
                {report.status === 'published' && (
                  <Dropdown menu={{ items: downloadMenuItems }} trigger={['click']}>
                    <Button type="primary" icon={<DownloadOutlined />}>
                      下载报告 <DownOutlined />
                    </Button>
                  </Dropdown>
                )}
              </Space>
            </div>
            <Descriptions bordered column={2}>
              <Descriptions.Item label="报告编号">{report.report_code}</Descriptions.Item>
              <Descriptions.Item label="报告名称">{report.report_name}</Descriptions.Item>
              <Descriptions.Item label="报告类型">{getReportTypeText(report.report_type)}</Descriptions.Item>
              <Descriptions.Item label="状态">{getStatusTag(report.status)}</Descriptions.Item>
              <Descriptions.Item label="生成时间">
                {report.generated_at ? new Date(report.generated_at).toLocaleString('zh-CN') : '-'}
              </Descriptions.Item>
              <Descriptions.Item label="发布时间">
                {report.published_at ? new Date(report.published_at).toLocaleString('zh-CN') : '-'}
              </Descriptions.Item>
              <Descriptions.Item label="文件格式">{report.file_format || '-'}</Descriptions.Item>
              <Descriptions.Item label="文件大小">
                {report.file_size ? `${(report.file_size / 1024).toFixed(2)} KB` : '-'}
              </Descriptions.Item>
              <Descriptions.Item label="版本号">{report.version || '-'}</Descriptions.Item>
              <Descriptions.Item label="文件路径" span={2}>
                {report.file_path || '-'}
              </Descriptions.Item>
              {report.report_content && (
                <Descriptions.Item label="报告内容预览" span={2}>
                  <div 
                    style={{ 
                      maxHeight: '400px', 
                      overflow: 'auto',
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                      padding: '12px',
                      backgroundColor: '#f5f5f5',
                      borderRadius: '4px',
                      lineHeight: '1.6'
                    }}
                  >
                    {report.report_content.substring(0, 500)}
                    {report.report_content.length > 500 && '...'}
                    {report.report_content.length > 500 && (
                      <div style={{ marginTop: '8px' }}>
                        <a onClick={handlePreview}>查看完整内容</a>
                      </div>
                    )}
                  </div>
                </Descriptions.Item>
              )}
            </Descriptions>
          </Card>
        )}
      </Spin>

      <Modal
        title="报告预览"
        open={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        footer={null}
        width={900}
      >
        {report?.report_content ? (
          <div 
            style={{ 
              maxHeight: '600px', 
              overflow: 'auto',
              whiteSpace: 'pre-wrap',
              wordBreak: 'break-word',
              padding: '16px',
              lineHeight: '1.8',
              fontFamily: 'Arial, sans-serif'
            }}
          >
            {report.report_content.split('\n').map((line: string, index: number) => {
              // 处理 Markdown 格式
              if (line.startsWith('# ')) {
                return <h1 key={index} style={{ fontSize: '24px', fontWeight: 'bold', marginTop: '16px', marginBottom: '12px' }}>{line.substring(2)}</h1>
              } else if (line.startsWith('## ')) {
                return <h2 key={index} style={{ fontSize: '20px', fontWeight: 'bold', marginTop: '14px', marginBottom: '10px' }}>{line.substring(3)}</h2>
              } else if (line.startsWith('### ')) {
                return <h3 key={index} style={{ fontSize: '16px', fontWeight: 'bold', marginTop: '12px', marginBottom: '8px' }}>{line.substring(4)}</h3>
              } else if (line.startsWith('- **')) {
                // 处理列表项
                const parts = line.match(/\*\*(.*?)\*\*:\s*(.*)/)
                if (parts) {
                  return (
                    <div key={index} style={{ marginLeft: '20px', marginBottom: '4px' }}>
                      <strong>{parts[1]}:</strong> {parts[2]}
                    </div>
                  )
                }
                return <div key={index} style={{ marginLeft: '20px', marginBottom: '4px' }}>{line.substring(2)}</div>
              } else if (line.trim() === '') {
                return <br key={index} />
              } else {
                return <div key={index} style={{ marginBottom: '8px' }}>{line}</div>
              }
            })}
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '40px', color: '#999' }}>
            暂无报告内容
          </div>
        )}
      </Modal>
    </div>
  )
}

export default ReportDetail

