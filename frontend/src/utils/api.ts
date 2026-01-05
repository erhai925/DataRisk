/**
 * API工具函数
 */
const API_BASE = 'http://localhost:8000'

export interface ApiResponse<T> {
  data?: T
  error?: string
  message?: string
}

/**
 * 通用API请求函数
 */
async function request<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${endpoint}`
  
  const defaultHeaders: HeadersInit = {
    'Content-Type': 'application/json',
  }

  // 从localStorage获取token
  const token = localStorage.getItem('token')
  if (token) {
    defaultHeaders['Authorization'] = `Bearer ${token}`
  }

  // 创建超时控制器
  const controller = new AbortController()
  const timeoutId = setTimeout(() => controller.abort(), 60000) // 60秒超时（报告查询可能需要更长时间）

  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
      signal: controller.signal,
    })
    
    clearTimeout(timeoutId)

    if (!response.ok) {
      // 处理401未授权错误
      if (response.status === 401) {
        // 清除token
        localStorage.removeItem('token')
        localStorage.removeItem('token_type')
        localStorage.removeItem('user')
        
        // 跳转到登录页（如果不在登录页）
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
        
        const error = await response.json().catch(() => ({ detail: '无效的认证凭证，请重新登录' }))
        throw new Error(error.detail || '无效的认证凭证，请重新登录')
      }
      
      // 尝试解析 JSON 错误响应
      let errorData: any = {}
      const contentType = response.headers.get('content-type') || ''
      
      if (contentType.includes('application/json')) {
        try {
          errorData = await response.json()
        } catch (e) {
          // JSON 解析失败，尝试获取文本内容
          const text = await response.text().catch(() => '')
          errorData = { detail: text || '请求失败', raw_content: text }
        }
      } else {
        // 非 JSON 响应，获取文本内容
        const text = await response.text().catch(() => '')
        errorData = {
          detail: `服务器返回了非 JSON 格式的响应 (${contentType})`,
          raw_content: text.substring(0, 500),
          status_code: response.status
        }
      }
      
      const errorMessage = errorData.detail || errorData.message || errorData.raw_content || `HTTP error! status: ${response.status}`
      throw new Error(errorMessage)
    }

    return response.json()
  } catch (error: any) {
    clearTimeout(timeoutId)
    // 处理超时错误
    if (error.name === 'AbortError') {
      throw new Error('请求超时，请检查网络连接或稍后重试')
    }
    throw error
  }
}

/**
 * GET请求
 */
export async function get<T>(endpoint: string): Promise<T> {
  return request<T>(endpoint, { method: 'GET' })
}

/**
 * POST请求
 */
export async function post<T>(endpoint: string, data?: any): Promise<T> {
  return request<T>(endpoint, {
    method: 'POST',
    body: data ? JSON.stringify(data) : undefined,
  })
}

/**
 * PUT请求
 */
export async function put<T>(endpoint: string, data?: any): Promise<T> {
  return request<T>(endpoint, {
    method: 'PUT',
    body: data ? JSON.stringify(data) : undefined,
  })
}

/**
 * DELETE请求
 */
export async function del<T>(endpoint: string): Promise<T> {
  return request<T>(endpoint, { method: 'DELETE' })
}

/**
 * 评估相关API
 */
export const assessmentApi = {
  list: () => get<any[]>('/api/assessment-prep/assessments'),
  get: (id: number) => get<any>(`/api/assessment-prep/assessments/${id}`),
  create: (data: any) => post<any>('/api/assessment-prep/assessments', data),
  update: (id: number, data: any) => put<any>(`/api/assessment-prep/assessments/${id}`, data),
  delete: (id: number) => del(`/api/assessment-prep/assessments/${id}`),
}

/**
 * 数据资产相关API
 */
export const assetApi = {
  list: () => get<any[]>('/api/tech-detection/data-assets'),
  get: (id: number) => get<any>(`/api/tech-detection/data-assets/${id}`),
}

/**
 * 风险评估项相关API
 */
export const riskItemApi = {
  list: (assessmentId?: number) => {
    const params = assessmentId ? `?assessment_id=${assessmentId}` : ''
    return get<any[]>(`/api/risk-assessment/risk-items${params}`)
  },
  get: (id: number) => get<any>(`/api/risk-assessment/risk-items/${id}`),
}

/**
 * 风险分析相关API
 */
export const riskAnalysisApi = {
  list: (assessmentId?: number) => {
    const params = assessmentId ? `?assessment_id=${assessmentId}` : ''
    return get<any[]>(`/api/risk-analysis/risk-analyses${params}`)
  },
  get: (id: number) => get<any>(`/api/risk-analysis/risk-analyses/${id}`),
}

/**
 * 风险处置相关API
 */
export const disposalApi = {
  suggestions: {
    list: () => get<any[]>('/api/risk-disposal/disposal-suggestions'),
    get: (id: number) => get<any>(`/api/risk-disposal/disposal-suggestions/${id}`),
  },
  tasks: {
    list: () => get<any[]>('/api/risk-disposal/disposal-tasks'),
    get: (id: number) => get<any>(`/api/risk-disposal/disposal-tasks/${id}`),
  },
}

/**
 * 报告相关API
 */
export const reportApi = {
  list: () => get<any[]>('/api/report/reports'),
  get: (id: number) => get<any>(`/api/report/reports/${id}`),
  download: (id: number, format: string = 'pdf') => {
    const API_BASE = 'http://localhost:8000'
    const token = localStorage.getItem('token')
    return fetch(`${API_BASE}/api/report/reports/${id}/download?format=${format}`, {
      headers: {
        'Authorization': `Bearer ${token}`,
      },
    })
  },
}

export default {
  get,
  post,
  put,
  del,
  assessmentApi,
  assetApi,
  riskItemApi,
  riskAnalysisApi,
  disposalApi,
  reportApi,
}

