import React, { useState, useEffect } from 'react'
import { Form, Input, Button, Card, message, Space } from 'antd'
import { UserOutlined, LockOutlined, ReloadOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const API_BASE = 'http://localhost:8000'

const Login: React.FC = () => {
  const navigate = useNavigate()
  const [form] = Form.useForm()
  const [captchaId, setCaptchaId] = useState<string>('')
  const [captchaUrl, setCaptchaUrl] = useState<string>('')
  const [loading, setLoading] = useState(false)

  // 加载验证码
  const loadCaptcha = async () => {
    try {
      // 添加时间戳避免缓存
      const url = `${API_BASE}/api/auth/captcha?t=${Date.now()}`
      console.log('加载验证码:', url)
      
      const response = await fetch(url, {
        method: 'GET',
        cache: 'no-cache',
      })
      
      console.log('验证码响应状态:', response.status, response.statusText)
      console.log('响应头:', Object.fromEntries(response.headers.entries()))
      
      if (!response.ok) {
        const errorText = await response.text()
        console.error('验证码响应错误:', errorText)
        throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`)
      }
      
      const captchaId = response.headers.get('X-Captcha-Id') || response.headers.get('x-captcha-id')
      console.log('验证码ID:', captchaId)
      
      if (captchaId) {
        setCaptchaId(captchaId)
      } else {
        console.warn('未获取到验证码ID，但继续加载图片')
      }
      
      const blob = await response.blob()
      console.log('验证码图片大小:', blob.size, 'bytes, 类型:', blob.type)
      
      if (blob.size === 0) {
        throw new Error('验证码图片为空')
      }
      
      if (!blob.type.startsWith('image/')) {
        // 可能是错误信息，尝试读取文本
        const text = await blob.text()
        console.error('非图片响应:', text)
        throw new Error(`验证码响应不是图片: ${text.substring(0, 100)}`)
      }
      
      // 清理旧的URL
      if (captchaUrl) {
        URL.revokeObjectURL(captchaUrl)
      }
      
      const objectUrl = URL.createObjectURL(blob)
      setCaptchaUrl(objectUrl)
      console.log('验证码加载成功')
    } catch (error: any) {
      console.error('验证码加载失败:', error)
      message.error(`验证码加载失败: ${error.message || '未知错误'}`)
      // 3秒后重试
      setTimeout(() => {
        loadCaptcha()
      }, 3000)
    }
  }

  useEffect(() => {
    loadCaptcha()
  }, [])

  const onFinish = async (values: any) => {
    setLoading(true)
    try {
      // 使用FormData发送登录请求（OAuth2格式）
      const formData = new FormData()
      formData.append('username', values.username)
      formData.append('password', values.password)
      
      const response = await fetch(`${API_BASE}/api/auth/login?captcha_id=${captchaId}&captcha_code=${values.captcha}`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || '登录失败')
      }

      const data = await response.json()
      
      // 保存token
      localStorage.setItem('token', data.access_token)
      localStorage.setItem('token_type', data.token_type)
      
      // 获取用户信息
      const userResponse = await fetch(`${API_BASE}/api/auth/me`, {
        headers: {
          'Authorization': `Bearer ${data.access_token}`
        }
      })
      
      if (userResponse.ok) {
        const user = await userResponse.json()
        localStorage.setItem('user', JSON.stringify(user))
      }
      
      message.success('登录成功')
      navigate('/dashboard')
    } catch (error: any) {
      message.error(error.message || '登录失败')
      loadCaptcha() // 重新加载验证码
      form.setFieldsValue({ captcha: '' }) // 清空验证码输入
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      minHeight: '100vh', 
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' 
    }}>
      <Card 
        title={
          <div style={{ textAlign: 'center', fontSize: '20px', fontWeight: 'bold' }}>
            数据安全风险评估管理平台
          </div>
        }
        style={{ width: 420, boxShadow: '0 4px 12px rgba(0,0,0,0.15)' }}
      >
        <Form
          form={form}
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: '请输入用户名!' }]}
          >
            <Input 
              prefix={<UserOutlined />} 
              placeholder="用户名" 
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码!' }]}
          >
            <Input.Password 
              prefix={<LockOutlined />} 
              placeholder="密码" 
            />
          </Form.Item>

          <Form.Item
            name="captcha"
            rules={[{ required: true, message: '请输入验证码!' }]}
          >
            <Space.Compact style={{ width: '100%' }}>
              <Input 
                placeholder="验证码" 
                style={{ flex: 1 }}
                maxLength={4}
              />
              <div 
                style={{ 
                  width: 120, 
                  height: 40, 
                  cursor: 'pointer',
                  border: '1px solid #d9d9d9',
                  borderRadius: '4px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  background: '#f5f5f5'
                }}
                onClick={loadCaptcha}
                title="点击刷新验证码"
              >
                {captchaUrl ? (
                  <img 
                    src={captchaUrl} 
                    alt="验证码" 
                    style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                  />
                ) : (
                  <ReloadOutlined />
                )}
              </div>
            </Space.Compact>
          </Form.Item>

          <Form.Item>
            <Button 
              type="primary" 
              htmlType="submit" 
              block 
              loading={loading}
              style={{ height: '40px', fontSize: '16px' }}
            >
              登录
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  )
}

export default Login
