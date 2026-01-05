import React, { useState, useEffect } from 'react'
import { Card, Steps, Tag, Spin, Empty, Button } from 'antd'
import { 
  CheckCircleOutlined, 
  ClockCircleOutlined, 
  FileTextOutlined,
  TeamOutlined,
  SolutionOutlined,
  WarningOutlined,
  FileDoneOutlined,
  RightOutlined
} from '@ant-design/icons'
import { assessmentApi, get } from '../utils/api'

const { Step } = Steps

interface WorkflowStep {
  title: string
  description: string
  status: 'wait' | 'process' | 'finish' | 'error'
  icon: React.ReactNode
  completed: boolean
  data?: any
}

interface AssessmentWorkflowProps {
  assessmentId?: number
  assessment?: any
}

const AssessmentWorkflow: React.FC<AssessmentWorkflowProps> = ({ assessmentId, assessment: propAssessment }) => {
  const [assessment, setAssessment] = useState<any>(propAssessment)
  const [workflowSteps, setWorkflowSteps] = useState<WorkflowStep[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (assessmentId) {
      loadAssessmentDetails()
    } else if (propAssessment) {
      setAssessment(propAssessment)
      loadWorkflowData(propAssessment)
    }
  }, [assessmentId, propAssessment])

  const loadAssessmentDetails = async () => {
    if (!assessmentId) return
    setLoading(true)
    try {
      const data = await assessmentApi.get(assessmentId)
      setAssessment(data)
      await loadWorkflowData(data)
    } catch (error) {
      console.error('加载评估详情失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadWorkflowData = async (assess: any) => {
    if (!assess) return
    
    setLoading(true)
    try {
      // 并行加载所有相关数据
      const [scope, team, plan, riskItems, reports] = await Promise.all([
        get(`/api/assessment-prep/assessments/${assess.id}/scope`).catch(() => null),
        get(`/api/assessment-prep/assessments/${assess.id}/team`).catch(() => []),
        get(`/api/assessment-prep/assessments/${assess.id}/plan`).catch(() => null),
        get(`/api/risk-assessment/risk-items?assessment_id=${assess.id}`).catch(() => []),
        get(`/api/report/reports?assessment_id=${assess.id}`).catch(() => []),
      ])
      
      // 确保report是数组
      const report = Array.isArray(reports) ? reports : []

      // 确定当前步骤
      const currentStatus = assess.status
      let currentStepIndex = 0

      // 根据状态和完成情况确定当前步骤
      if (currentStatus === 'draft') {
        currentStepIndex = 0
      } else if (currentStatus === 'preparing') {
        currentStepIndex = scope ? (team && team.length > 0 ? (plan ? 3 : 2) : 1) : 0
      } else if (currentStatus === 'in_progress') {
        currentStepIndex = riskItems && riskItems.length > 0 ? 4 : 3
      } else if (currentStatus === 'completed') {
        currentStepIndex = report && report.length > 0 ? 5 : 4
      }

      const steps: WorkflowStep[] = [
        {
          title: '评估目标',
          description: '定义评估目标和范围',
          status: assess.target_id ? 'finish' : 'wait',
          icon: <FileTextOutlined />,
          completed: !!assess.target_id,
          data: { hasTarget: !!assess.target_id }
        },
        {
          title: '评估范围',
          description: '确定评估范围和边界',
          status: scope ? 'finish' : (currentStepIndex >= 1 ? 'process' : 'wait'),
          icon: <SolutionOutlined />,
          completed: !!scope,
          data: { scope }
        },
        {
          title: '评估团队',
          description: '组建评估团队',
          status: team && team.length > 0 ? 'finish' : (currentStepIndex >= 2 ? 'process' : 'wait'),
          icon: <TeamOutlined />,
          completed: team && team.length > 0,
          data: { teamCount: team?.length || 0 }
        },
        {
          title: '评估方案',
          description: '制定评估方案和计划',
          status: plan ? 'finish' : (currentStepIndex >= 3 ? 'process' : 'wait'),
          icon: <FileTextOutlined />,
          completed: !!plan,
          data: { plan, approved: plan?.approval_status === 'approved' }
        },
        {
          title: '风险评估',
          description: '执行风险评估和识别',
          status: riskItems && riskItems.length > 0 ? 'finish' : (currentStepIndex >= 4 ? 'process' : 'wait'),
          icon: <WarningOutlined />,
          completed: riskItems && riskItems.length > 0,
          data: { riskCount: riskItems?.length || 0 }
        },
        {
          title: '报告生成',
          description: '生成评估报告',
          status: report && report.length > 0 ? 'finish' : (currentStepIndex >= 5 ? 'process' : 'wait'),
          icon: <FileDoneOutlined />,
          completed: report && report.length > 0,
          data: { reportCount: report?.length || 0 }
        }
      ]

      // 如果已完成，所有步骤都应该是finish
      if (currentStatus === 'completed') {
        steps.forEach(step => {
          if (step.completed) {
            step.status = 'finish'
          }
        })
      }

      setWorkflowSteps(steps)
    } catch (error) {
      console.error('加载工作流数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusTag = (status: string) => {
    const statusMap: Record<string, { color: string; text: string }> = {
      draft: { color: 'default', text: '草稿' },
      preparing: { color: 'processing', text: '准备中' },
      in_progress: { color: 'processing', text: '进行中' },
      completed: { color: 'success', text: '已完成' },
      cancelled: { color: 'error', text: '已取消' },
    }
    const statusInfo = statusMap[status] || { color: 'default', text: status }
    return <Tag color={statusInfo.color}>{statusInfo.text}</Tag>
  }

  if (loading && !assessment) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </div>
    )
  }

  if (!assessment) {
    return <Empty description="请选择评估项目" />
  }

  return (
    <Card 
      title={
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>
            <FileTextOutlined style={{ marginRight: 8 }} />
            评估工作流程 - {assessment.name}
          </span>
          {getStatusTag(assessment.status)}
        </div>
      }
      loading={loading}
    >
      <Steps 
        current={workflowSteps.findIndex(step => step.status === 'process')}
        status={assessment.status === 'cancelled' ? 'error' : 'process'}
        direction="horizontal"
        style={{ marginBottom: 24 }}
      >
        {workflowSteps.map((step, index) => (
          <Step
            key={index}
            title={step.title}
            description={step.description}
            status={step.status}
            icon={step.status === 'finish' ? <CheckCircleOutlined /> : step.icon}
          />
        ))}
      </Steps>

      {/* 详细任务列表 */}
      <div style={{ marginTop: 24 }}>
        <h3 style={{ marginBottom: 16 }}>任务详情</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 16 }}>
          {workflowSteps.map((step, index) => (
            <Card
              key={index}
              size="small"
              style={{
                border: step.completed ? '1px solid #52c41a' : step.status === 'process' ? '1px solid #1890ff' : '1px solid #d9d9d9',
                backgroundColor: step.completed ? '#f6ffed' : step.status === 'process' ? '#e6f7ff' : '#fafafa'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: 8 }}>
                {step.completed ? (
                  <CheckCircleOutlined style={{ color: '#52c41a', marginRight: 8 }} />
                ) : step.status === 'process' ? (
                  <ClockCircleOutlined style={{ color: '#1890ff', marginRight: 8 }} />
                ) : (
                  <ClockCircleOutlined style={{ color: '#d9d9d9', marginRight: 8 }} />
                )}
                <strong>{step.title}</strong>
              </div>
              <div style={{ color: '#666', fontSize: 12, marginBottom: 8 }}>
                {step.description}
              </div>
              {step.data && (
                <div style={{ fontSize: 12, color: '#999' }}>
                  {step.data.scope && <div>✓ 评估范围已确定</div>}
                  {step.data.teamCount > 0 && <div>✓ 团队成员: {step.data.teamCount} 人</div>}
                  {step.data.plan && (
                    <div>
                      {step.data.approved ? '✓ 方案已审批' : '⚠ 方案待审批'}
                    </div>
                  )}
                  {step.data.riskCount > 0 && <div>✓ 已识别风险: {step.data.riskCount} 项</div>}
                  {step.data.reportCount > 0 && <div>✓ 已生成报告: {step.data.reportCount} 份</div>}
                </div>
              )}
            </Card>
          ))}
        </div>
      </div>
    </Card>
  )
}

export default AssessmentWorkflow

