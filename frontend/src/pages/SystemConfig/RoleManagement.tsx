import React, { useState, useEffect } from 'react'
import { Table, Button, Modal, Form, Input, message, Space, Tag, Popconfirm } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { request } from '../../utils/api'

interface Role {
  id: number
  name: string
  code: string
  description?: string
  permissions?: string[]
  is_active: boolean
  created_at: string
}

const RoleManagement: React.FC = () => {
  const [roles, setRoles] = useState<Role[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingRole, setEditingRole] = useState<Role | null>(null)
  const [form] = Form.useForm()

  const fetchRoles = async () => {
    setLoading(true)
    try {
      // 模拟数据，实际应该从API获取
      const mockRoles: Role[] = [
        {
          id: 1,
          name: '系统管理员',
          code: 'admin',
          description: '拥有系统所有权限',
          permissions: ['*'],
          is_active: true,
          created_at: '2024-01-01',
        },
        {
          id: 2,
          name: '评估人员',
          code: 'assessor',
          description: '可以进行评估操作',
          permissions: ['assessment:read', 'assessment:write', 'report:read'],
          is_active: true,
          created_at: '2024-01-01',
        },
        {
          id: 3,
          name: '审计人员',
          code: 'auditor',
          description: '可以查看报告和审计',
          permissions: ['report:read', 'audit:read'],
          is_active: true,
          created_at: '2024-01-01',
        },
      ]
      setRoles(mockRoles)
    } catch (error: any) {
      message.error('获取角色列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRoles()
  }, [])

  const handleCreate = () => {
    setEditingRole(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (role: Role) => {
    setEditingRole(role)
    form.setFieldsValue(role)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      // 实际应该调用API删除
      setRoles(roles.filter(r => r.id !== id))
      message.success('删除成功')
    } catch (error: any) {
      message.error('删除失败: ' + (error.message || '未知错误'))
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingRole) {
        // 更新
        setRoles(roles.map(r => r.id === editingRole.id ? { ...r, ...values } : r))
        message.success('更新成功')
      } else {
        // 创建
        const newRole: Role = {
          id: Date.now(),
          ...values,
          is_active: true,
          created_at: new Date().toISOString().split('T')[0],
        }
        setRoles([...roles, newRole])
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
      title: '角色名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '角色代码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
    },
    {
      title: '权限',
      dataIndex: 'permissions',
      key: 'permissions',
      render: (permissions: string[]) => {
        if (permissions?.includes('*')) {
          return <Tag color="red">全部权限</Tag>
        }
        return permissions?.map(p => <Tag key={p}>{p}</Tag>)
      },
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (isActive: boolean) => (
        <Tag color={isActive ? 'green' : 'red'}>{isActive ? '启用' : '禁用'}</Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Role) => (
        <Space>
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个角色吗？"
            onConfirm={() => handleDelete(record.id)}
          >
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <h2>角色管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建角色
        </Button>
      </div>
      <Table
        columns={columns}
        dataSource={roles}
        rowKey="id"
        loading={loading}
        pagination={{ pageSize: 10 }}
      />
      <Modal
        title={editingRole ? '编辑角色' : '新建角色'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
        }}
        onOk={() => form.submit()}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="name"
            label="角色名称"
            rules={[{ required: true, message: '请输入角色名称' }]}
          >
            <Input placeholder="请输入角色名称" />
          </Form.Item>
          <Form.Item
            name="code"
            label="角色代码"
            rules={[{ required: true, message: '请输入角色代码' }]}
          >
            <Input placeholder="请输入角色代码（英文）" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea placeholder="请输入角色描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default RoleManagement






