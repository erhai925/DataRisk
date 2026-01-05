import React, { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, message, Space, Tree, Card, Row, Col } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'

interface Organization {
  id: number
  name: string
  code: string
  parent_id?: number
  description?: string
  contact_person?: string
  contact_phone?: string
  contact_email?: string
  is_active: boolean
}

const OrganizationManagement: React.FC = () => {
  const [organizations, setOrganizations] = useState<Organization[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingOrg, setEditingOrg] = useState<Organization | null>(null)
  const [form] = Form.useForm()

  const fetchOrganizations = async () => {
    setLoading(true)
    try {
      // 模拟数据，实际应该从API获取
      const mockOrgs: Organization[] = [
        {
          id: 1,
          name: '总公司',
          code: 'HQ',
          parent_id: undefined,
          description: '公司总部',
          contact_person: '张三',
          contact_phone: '010-12345678',
          contact_email: 'zhangsan@example.com',
          is_active: true,
        },
        {
          id: 2,
          name: '技术部',
          code: 'TECH',
          parent_id: 1,
          description: '技术部门',
          contact_person: '李四',
          contact_phone: '010-12345679',
          contact_email: 'lisi@example.com',
          is_active: true,
        },
        {
          id: 3,
          name: '安全部',
          code: 'SEC',
          parent_id: 1,
          description: '安全部门',
          contact_person: '王五',
          contact_phone: '010-12345680',
          contact_email: 'wangwu@example.com',
          is_active: true,
        },
      ]
      setOrganizations(mockOrgs)
    } catch (error: any) {
      message.error('获取组织列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchOrganizations()
  }, [])

  const handleCreate = () => {
    setEditingOrg(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (org: Organization) => {
    setEditingOrg(org)
    form.setFieldsValue(org)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      setOrganizations(organizations.filter(o => o.id !== id))
      message.success('删除成功')
    } catch (error: any) {
      message.error('删除失败: ' + (error.message || '未知错误'))
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingOrg) {
        setOrganizations(organizations.map(o => o.id === editingOrg.id ? { ...o, ...values } : o))
        message.success('更新成功')
      } else {
        const newOrg: Organization = {
          id: Date.now(),
          ...values,
          is_active: true,
        }
        setOrganizations([...organizations, newOrg])
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
    } catch (error: any) {
      message.error('操作失败: ' + (error.message || '未知错误'))
    }
  }

  const columns = [
    {
      title: '组织名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '组织代码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
    },
    {
      title: '联系人',
      dataIndex: 'contact_person',
      key: 'contact_person',
    },
    {
      title: '联系电话',
      dataIndex: 'contact_phone',
      key: 'contact_phone',
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Organization) => (
        <Space>
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <h2>组织架构管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建组织
        </Button>
      </div>
      <Row gutter={16}>
        <Col span={8}>
          <Card title="组织树" size="small">
            <Tree
              treeData={[
                {
                  title: '总公司',
                  key: '1',
                  children: [
                    { title: '技术部', key: '2' },
                    { title: '安全部', key: '3' },
                  ],
                },
              ]}
              defaultExpandAll
            />
          </Card>
        </Col>
        <Col span={16}>
          <Table
            columns={columns}
            dataSource={organizations}
            rowKey="id"
            loading={loading}
            pagination={{ pageSize: 10 }}
          />
        </Col>
      </Row>
      <Modal
        title={editingOrg ? '编辑组织' : '新建组织'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
        }}
        onOk={() => form.submit()}
        width={600}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="name"
            label="组织名称"
            rules={[{ required: true, message: '请输入组织名称' }]}
          >
            <Input placeholder="请输入组织名称" />
          </Form.Item>
          <Form.Item
            name="code"
            label="组织代码"
            rules={[{ required: true, message: '请输入组织代码' }]}
          >
            <Input placeholder="请输入组织代码（英文）" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea placeholder="请输入组织描述" rows={3} />
          </Form.Item>
          <Form.Item name="contact_person" label="联系人">
            <Input placeholder="请输入联系人" />
          </Form.Item>
          <Form.Item name="contact_phone" label="联系电话">
            <Input placeholder="请输入联系电话" />
          </Form.Item>
          <Form.Item name="contact_email" label="联系邮箱">
            <Input type="email" placeholder="请输入联系邮箱" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default OrganizationManagement






