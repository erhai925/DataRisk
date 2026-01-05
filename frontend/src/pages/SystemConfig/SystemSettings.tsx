import React, { useState, useEffect } from 'react'
import { Card, Form, Input, InputNumber, Switch, Button, message, Tabs, Select } from 'antd'
import { SaveOutlined } from '@ant-design/icons'

const { TabPane } = Tabs
const { TextArea } = Input

const SystemSettings: React.FC = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    // 加载系统配置
    loadSettings()
  }, [])

  const loadSettings = async () => {
    try {
      // 模拟数据，实际应该从API获取
      const mockSettings = {
        system: {
          appName: '数据安全风险评估管理平台',
          appVersion: '1.0.0',
          sessionTimeout: 30,
          maxLoginAttempts: 5,
          passwordMinLength: 8,
          passwordComplexity: true,
        },
        security: {
          enableTwoFactor: false,
          tokenExpireMinutes: 480,
          enableIpWhitelist: false,
          ipWhitelist: '',
          enableAuditLog: true,
        },
        notification: {
          enableEmail: false,
          smtpHost: '',
          smtpPort: 587,
          smtpUser: '',
          smtpPassword: '',
          emailFrom: '',
        },
        backup: {
          enableAutoBackup: true,
          backupInterval: 24,
          backupRetention: 30,
          backupPath: '/backup',
        },
      }
      form.setFieldsValue(mockSettings)
    } catch (error: any) {
      message.error('加载配置失败: ' + (error.message || '未知错误'))
    }
  }

  const handleSave = async (values: any) => {
    setLoading(true)
    try {
      // 实际应该调用API保存
      console.log('保存配置:', values)
      message.success('保存成功')
    } catch (error: any) {
      message.error('保存失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2>系统参数配置</h2>
      <Form form={form} layout="vertical" onFinish={handleSave}>
        <Tabs defaultActiveKey="system">
          <TabPane tab="系统设置" key="system">
            <Card>
              <Form.Item name={['system', 'appName']} label="系统名称">
                <Input />
              </Form.Item>
              <Form.Item name={['system', 'appVersion']} label="系统版本">
                <Input disabled />
              </Form.Item>
              <Form.Item name={['system', 'sessionTimeout']} label="会话超时时间（分钟）">
                <InputNumber min={5} max={1440} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['system', 'maxLoginAttempts']} label="最大登录尝试次数">
                <InputNumber min={3} max={10} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['system', 'passwordMinLength']} label="密码最小长度">
                <InputNumber min={6} max={20} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['system', 'passwordComplexity']} label="启用密码复杂度要求" valuePropName="checked">
                <Switch />
              </Form.Item>
            </Card>
          </TabPane>
          <TabPane tab="安全设置" key="security">
            <Card>
              <Form.Item name={['security', 'enableTwoFactor']} label="启用双因素认证" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name={['security', 'tokenExpireMinutes']} label="Token过期时间（分钟）">
                <InputNumber min={30} max={1440} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['security', 'enableIpWhitelist']} label="启用IP白名单" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name={['security', 'ipWhitelist']} label="IP白名单（每行一个）">
                <TextArea rows={5} placeholder="192.168.1.1&#10;10.0.0.0/8" />
              </Form.Item>
              <Form.Item name={['security', 'enableAuditLog']} label="启用审计日志" valuePropName="checked">
                <Switch />
              </Form.Item>
            </Card>
          </TabPane>
          <TabPane tab="通知设置" key="notification">
            <Card>
              <Form.Item name={['notification', 'enableEmail']} label="启用邮件通知" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name={['notification', 'smtpHost']} label="SMTP服务器">
                <Input placeholder="smtp.example.com" />
              </Form.Item>
              <Form.Item name={['notification', 'smtpPort']} label="SMTP端口">
                <InputNumber min={1} max={65535} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['notification', 'smtpUser']} label="SMTP用户名">
                <Input />
              </Form.Item>
              <Form.Item name={['notification', 'smtpPassword']} label="SMTP密码">
                <Input.Password />
              </Form.Item>
              <Form.Item name={['notification', 'emailFrom']} label="发件人邮箱">
                <Input type="email" />
              </Form.Item>
            </Card>
          </TabPane>
          <TabPane tab="备份设置" key="backup">
            <Card>
              <Form.Item name={['backup', 'enableAutoBackup']} label="启用自动备份" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item name={['backup', 'backupInterval']} label="备份间隔（小时）">
                <InputNumber min={1} max={168} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['backup', 'backupRetention']} label="备份保留天数">
                <InputNumber min={1} max={365} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name={['backup', 'backupPath']} label="备份路径">
                <Input placeholder="/backup" />
              </Form.Item>
            </Card>
          </TabPane>
        </Tabs>
        <div style={{ marginTop: 24, textAlign: 'right' }}>
          <Button type="primary" icon={<SaveOutlined />} htmlType="submit" loading={loading}>
            保存配置
          </Button>
        </div>
      </Form>
    </div>
  )
}

export default SystemSettings






