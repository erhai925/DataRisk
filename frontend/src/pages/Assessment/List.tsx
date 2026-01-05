import React, { useState, useEffect } from 'react'
import { Table, Button, Space, Tag, message, Spin, Modal, Form, Input, DatePicker, Select } from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { assessmentApi } from '../../utils/api'
import AssessmentOverview from '../../components/AssessmentOverview'
import dayjs from 'dayjs'

const { Option } = Select

const AssessmentList: React.FC = () => {
  const navigate = useNavigate()
  const [data, setData] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [form] = Form.useForm()
  const [targets, setTargets] = useState<any[]>([])

  useEffect(() => {
    loadData()
    loadTargets()
  }, [])
  
  const loadTargets = async () => {
    try {
      // 获取评估目标列表
      const response = await fetch('http://localhost:8000/api/assessment-prep/assessment-targets', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      })
      if (response.ok) {
        const data = await response.json()
        setTargets(data || [])
      }
    } catch (error) {
      console.error('加载评估目标失败:', error)
    }
  }

  const loadData = async () => {
    setLoading(true)
    try {
      const assessments = await assessmentApi.list()
      setData(assessments || [])
    } catch (error: any) {
      console.error('加载评估列表失败:', error)
      message.error('加载评估列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = async (record: any) => {
    try {
      // 获取完整的评估数据
      const assessment = await assessmentApi.get(record.id)
      setEditingId(record.id)
      
      // 填充表单数据
      form.setFieldsValue({
        name: assessment.name,
        code: assessment.code,
        target_id: assessment.target_id,
        description: assessment.description,
        start_date: assessment.start_date ? dayjs(assessment.start_date) : null,
        end_date: assessment.end_date ? dayjs(assessment.end_date) : null,
        status: assessment.status || 'draft',
      })
      
      setModalVisible(true)
    } catch (error: any) {
      console.error('加载评估详情失败:', error)
      message.error('加载评估详情失败: ' + (error.message || '未知错误'))
    }
  }

  const handleModalCancel = () => {
    setModalVisible(false)
    setEditingId(null)
    form.resetFields()
  }

  const columns = [
    {
      title: '评估编号',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '评估名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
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
      },
    },
    {
      title: '开始时间',
      dataIndex: 'start_date',
      key: 'start_date',
      render: (date: string) => date ? new Date(date).toLocaleDateString('zh-CN') : '-',
    },
    {
      title: '结束时间',
      dataIndex: 'end_date',
      key: 'end_date',
      render: (date: string) => date ? new Date(date).toLocaleDateString('zh-CN') : '-',
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space size="middle">
          <a onClick={() => navigate(`/assessments/${record.id}`)}>查看</a>
          <a onClick={() => handleEdit(record)}>编辑</a>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <h1>评估管理</h1>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalVisible(true)}>
          新建评估
        </Button>
      </div>
      
      <Modal
        title={editingId ? "编辑评估" : "新建评估"}
        open={modalVisible}
        onCancel={handleModalCancel}
        onOk={() => form.submit()}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={async (values) => {
            try {
              // 格式化日期
              const assessmentData = {
                ...values,
                start_date: values.start_date ? values.start_date.format('YYYY-MM-DD') : null,
                end_date: values.end_date ? values.end_date.format('YYYY-MM-DD') : null,
              }
              
              // 如果是新建，设置默认状态
              if (!editingId && !assessmentData.status) {
                assessmentData.status = 'draft'
              }
              
              console.log(editingId ? '更新评估数据:' : '提交评估数据:', assessmentData)
              
              let result
              if (editingId) {
                // 更新评估
                result = await assessmentApi.update(editingId, assessmentData)
                console.log('更新成功:', result)
                message.success('更新成功')
              } else {
                // 创建评估
                result = await assessmentApi.create(assessmentData)
                console.log('创建成功:', result)
                message.success('创建成功')
              }
              
              setModalVisible(false)
              setEditingId(null)
              form.resetFields()
              loadData() // 重新加载列表
            } catch (error: any) {
              console.error(editingId ? '更新评估失败:' : '创建评估失败:', error)
              // 处理不同的错误格式
              let errorMessage = editingId ? '更新失败' : '创建失败'
              if (error.message) {
                errorMessage = error.message
              } else if (error.detail) {
                errorMessage = error.detail
              } else if (typeof error === 'string') {
                errorMessage = error
              } else if (error.response) {
                // 处理 HTTP 响应错误
                const response = error.response
                if (response.data) {
                  if (typeof response.data === 'string') {
                    errorMessage = response.data
                  } else if (response.data.detail) {
                    errorMessage = response.data.detail
                  } else if (response.data.message) {
                    errorMessage = response.data.message
                  }
                }
              }
              message.error(errorMessage)
            }
          }}
        >
          <Form.Item
            name="name"
            label="评估名称"
            rules={[{ required: true, message: '请输入评估名称' }]}
          >
            <Input placeholder="请输入评估名称" />
          </Form.Item>
          <Form.Item
            name="code"
            label="评估编号"
            rules={[{ required: true, message: '请输入评估编号' }]}
          >
            <Input placeholder="请输入评估编号，如：ASSESS-2025-001" />
          </Form.Item>
          <Form.Item
            name="target_id"
            label="评估目标"
            rules={[{ required: true, message: '请选择评估目标' }]}
          >
            <Select placeholder="请选择评估目标">
              {targets.map((target: any) => (
                <Option key={target.id} value={target.id}>
                  {target.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item
            name="description"
            label="评估描述"
          >
            <Input.TextArea rows={4} placeholder="请输入评估描述" />
          </Form.Item>
          <Form.Item
            name="start_date"
            label="开始时间"
          >
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item
            name="end_date"
            label="结束时间"
          >
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item
            name="status"
            label={editingId ? "状态" : "初始状态"}
            initialValue="draft"
          >
            <Select>
              <Option value="draft">草稿</Option>
              <Option value="preparing">准备中</Option>
              <Option value="in_progress">进行中</Option>
              <Option value="completed">已完成</Option>
              <Option value="cancelled">已取消</Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
      
      {/* 评估管理概览 - 第一项内容 */}
      <AssessmentOverview assessments={data} targets={targets} />
      
      <Spin spinning={loading}>
        <Table columns={columns} dataSource={data} rowKey="id" />
      </Spin>
    </div>
  )
}

export default AssessmentList

