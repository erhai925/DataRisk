import React, { useEffect } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout as AntLayout, Menu, Avatar, Dropdown } from 'antd'
import {
  DashboardOutlined,
  FileTextOutlined,
  BarChartOutlined,
  FilePdfOutlined,
  UserOutlined,
  LogoutOutlined,
  SettingOutlined,
  DatabaseOutlined,
  WarningOutlined,
  TeamOutlined,
  SafetyOutlined,
  ApartmentOutlined,
  HistoryOutlined,
} from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

const Layout: React.FC = () => {
  const navigate = useNavigate()
  const location = useLocation()

  // 检查token是否存在
  useEffect(() => {
    const token = localStorage.getItem('token')
    if (!token) {
      navigate('/login')
    }
  }, [navigate])

  const menuItems = [
    {
      key: '/dashboard',
      icon: <DashboardOutlined />,
      label: '工作台',
    },
    {
      key: '/assessments',
      icon: <FileTextOutlined />,
      label: '评估管理',
    },
    {
      key: '/risk-analysis',
      icon: <BarChartOutlined />,
      label: '风险分析',
    },
    {
      key: '/data-assets',
      icon: <DatabaseOutlined />,
      label: '数据资产',
    },
    {
      key: '/risk-disposal',
      icon: <WarningOutlined />,
      label: '风险处置',
    },
    {
      key: '/reports',
      icon: <FilePdfOutlined />,
      label: '报告管理',
    },
    {
      key: '/system',
      icon: <SettingOutlined />,
      label: '系统配置',
      children: [
        {
          key: '/system/users',
          icon: <UserOutlined />,
          label: '用户管理',
        },
        {
          key: '/system/roles',
          icon: <TeamOutlined />,
          label: '角色管理',
        },
        {
          key: '/system/organizations',
          icon: <ApartmentOutlined />,
          label: '组织架构',
        },
        {
          key: '/system/settings',
          icon: <SafetyOutlined />,
          label: '系统参数',
        },
        {
          key: '/system/logs',
          icon: <HistoryOutlined />,
          label: '日志管理',
        },
      ],
    },
  ]

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人中心',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
    },
  ]

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key)
  }

  const handleUserMenuClick = ({ key }: { key: string }) => {
    if (key === 'logout') {
      // 清除登录信息
      localStorage.removeItem('token')
      localStorage.removeItem('token_type')
      localStorage.removeItem('user')
      navigate('/login')
    } else if (key === 'profile') {
      // 跳转到个人中心
      // navigate('/profile')
    }
  }

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider width={200} theme="light">
        <div style={{ padding: '16px', textAlign: 'center', fontWeight: 'bold' }}>
          数据安全风险评估平台
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
        />
      </Sider>
      <AntLayout>
        <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', justifyContent: 'flex-end', alignItems: 'center' }}>
          <Dropdown menu={{ items: userMenuItems, onClick: handleUserMenuClick }}>
            <Avatar style={{ cursor: 'pointer' }} icon={<UserOutlined />} />
          </Dropdown>
        </Header>
        <Content style={{ margin: '24px', background: '#fff', padding: '24px' }}>
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  )
}

export default Layout

