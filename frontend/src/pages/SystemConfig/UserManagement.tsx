import React, { useState, useEffect } from 'react'
import { 
  Table, Button, Modal, Form, Input, Select, message, 
  Space, Popconfirm, Tag, Card 
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'

const API_BASE = 'http://localhost:8000'

interface User {
  id: number
  username: string
  email: string
  full_name?: string
  phone?: string
  department?: string
  role: string
  is_active: boolean
  created_at: string
  last_login?: string
}

const UserManagement: React.FC = () => {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [form] = Form.useForm()
  const [pagination, setPagination] = useState({
    current: 1,
    pageSize: 10,
    total: 0,
  })

  const getToken = () => {
    return localStorage.getItem('token')
  }

  const fetchUsers = async (page = 1, pageSize = 10) => {
    setLoading(true)
    try {
      const response = await fetch(
        `${API_BASE}/api/users?page=${page}&page_size=${pageSize}`,
        {
          headers: {
            'Authorization': `Bearer ${getToken()}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (!response.ok) {
        // 处理401未授权错误
        if (response.status === 401) {
          localStorage.removeItem('token')
          localStorage.removeItem('token_type')
          localStorage.removeItem('user')
          window.location.href = '/login'
          return
        }
        
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || errorData.message || `HTTP ${response.status}: 获取用户列表失败`)
      }

      const data = await response.json()
      setUsers(data.items || [])
      setPagination({
        current: data.page || page,
        pageSize: data.page_size || pageSize,
        total: data.total || 0,
      })
    } catch (error: any) {
      console.error('获取用户列表失败:', error)
      message.error(error.message || '获取用户列表失败，请检查网络连接和服务状态')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchUsers()
  }, [])

  const handleCreate = () => {
    setEditingUser(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (user: User) => {
    setEditingUser(user)
    form.setFieldsValue({
      username: user.username,
      email: user.email,
      full_name: user.full_name,
      phone: user.phone,
      department: user.department,
      role: user.role,
      is_active: user.is_active,
    })
    setModalVisible(true)
  }

  const handleDelete = async (userId: number) => {
    try {
      const response = await fetch(`${API_BASE}/api/users/${userId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${getToken()}`
        }
      })

      if (!response.ok) {
        throw new Error('删除用户失败')
      }

      message.success('删除成功')
      fetchUsers(pagination.current, pagination.pageSize)
    } catch (error: any) {
      message.error(error.message || '删除用户失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      
      const url = editingUser 
        ? `${API_BASE}/api/users/${editingUser.id}`
        : `${API_BASE}/api/users`
      
      const method = editingUser ? 'PUT' : 'POST'
      
      const body = editingUser 
        ? { ...values }
        : { ...values, password: '12345678' } // 默认密码

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${getToken()}`
        },
        body: JSON.stringify(body),
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '操作失败')
      }

      message.success(editingUser ? '更新成功' : '创建成功')
      setModalVisible(false)
      fetchUsers(pagination.current, pagination.pageSize)
    } catch (error: any) {
      message.error(error.message || '操作失败')
    }
  }

  const columns: ColumnsType<User> = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: '姓名',
      dataIndex: 'full_name',
      key: 'full_name',
    },
    {
      title: '部门',
      dataIndex: 'department',
      key: 'department',
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      render: (role: string) => {
        const color = role === 'admin' ? 'red' : 'blue'
        return <Tag color={color}>{role === 'admin' ? '管理员' : '用户'}</Tag>
      },
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (isActive: boolean) => (
        <Tag color={isActive ? 'green' : 'red'}>
          {isActive ? '激活' : '禁用'}
        </Tag>
      ),
    },
    {
      title: '最后登录',
      dataIndex: 'last_login',
      key: 'last_login',
      render: (lastLogin?: string) => 
        lastLogin ? new Date(lastLogin).toLocaleString('zh-CN') : '-',
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个用户吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button
              type="link"
              danger
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div style={{ padding: '24px' }}>
      <Card>
        <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
          <h2>用户管理</h2>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={handleCreate}
          >
            新建用户
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={users}
          rowKey="id"
          loading={loading}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, pageSize) => {
              fetchUsers(page, pageSize)
            },
            onShowSizeChange: (current, size) => {
              fetchUsers(current, size)
            },
          }}
        />

        <Modal
          title={editingUser ? '编辑用户' : '新建用户'}
          open={modalVisible}
          onOk={handleSubmit}
          onCancel={() => setModalVisible(false)}
          width={600}
        >
          <Form
            form={form}
            layout="vertical"
          >
            {!editingUser && (
              <Form.Item
                name="username"
                label="用户名"
                rules={[{ required: true, message: '请输入用户名' }]}
              >
                <Input />
              </Form.Item>
            )}
            
            <Form.Item
              name="email"
              label="邮箱"
              rules={[
                { required: true, message: '请输入邮箱' },
                { type: 'email', message: '请输入有效的邮箱地址' }
              ]}
            >
              <Input />
            </Form.Item>

            {!editingUser && (
              <Form.Item
                name="password"
                label="密码"
                rules={[
                  { required: true, message: '请输入密码' },
                  { min: 8, message: '密码至少8位' }
                ]}
              >
                <Input.Password />
              </Form.Item>
            )}

            <Form.Item
              name="full_name"
              label="姓名"
            >
              <Input />
            </Form.Item>

            <Form.Item
              name="phone"
              label="手机号"
            >
              <Input />
            </Form.Item>

            <Form.Item
              name="department"
              label="部门"
            >
              <Input />
            </Form.Item>

            <Form.Item
              name="role"
              label="角色"
              rules={[{ required: true, message: '请选择角色' }]}
            >
              <Select>
                <Select.Option value="user">用户</Select.Option>
                <Select.Option value="admin">管理员</Select.Option>
              </Select>
            </Form.Item>

            {editingUser && (
              <Form.Item
                name="is_active"
                label="状态"
                valuePropName="checked"
              >
                <Select>
                  <Select.Option value={true}>激活</Select.Option>
                  <Select.Option value={false}>禁用</Select.Option>
                </Select>
              </Form.Item>
            )}
          </Form>
        </Modal>
      </Card>
    </div>
  )
}

export default UserManagement


