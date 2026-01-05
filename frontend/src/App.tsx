import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import Layout from './components/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import AssessmentList from './pages/Assessment/List'
import AssessmentDetail from './pages/Assessment/Detail'
import RiskAnalysis from './pages/RiskAnalysis'
import ReportList from './pages/Report/List'
import ReportDetail from './pages/Report/Detail'
import DataAssets from './pages/DataAssets'
import RiskDisposal from './pages/RiskDisposal'
import UserManagement from './pages/SystemConfig/UserManagement'
import RoleManagement from './pages/SystemConfig/RoleManagement'
import OrganizationManagement from './pages/SystemConfig/OrganizationManagement'
import SystemSettings from './pages/SystemConfig/SystemSettings'
import LogManagement from './pages/SystemConfig/LogManagement'
import './App.css'

function App() {
  return (
    <ConfigProvider locale={zhCN}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="assessments" element={<AssessmentList />} />
            <Route path="assessments/:id" element={<AssessmentDetail />} />
            <Route path="risk-analysis" element={<RiskAnalysis />} />
            <Route path="data-assets" element={<DataAssets />} />
            <Route path="risk-disposal" element={<RiskDisposal />} />
            <Route path="reports" element={<ReportList />} />
            <Route path="reports/:id" element={<ReportDetail />} />
            <Route path="system/users" element={<UserManagement />} />
            <Route path="system/roles" element={<RoleManagement />} />
            <Route path="system/organizations" element={<OrganizationManagement />} />
            <Route path="system/settings" element={<SystemSettings />} />
            <Route path="system/logs" element={<LogManagement />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  )
}

export default App

