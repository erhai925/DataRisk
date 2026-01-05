import React, { useState, useEffect } from 'react'
import { Table, Tag, Card, Spin, message } from 'antd'
import { assetApi } from '../utils/api'
import AssetLocationMap from '../components/AssetLocationMap'

const DataAssets: React.FC = () => {
  const [data, setData] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const assets = await assetApi.list()
      setData(assets || [])
    } catch (error: any) {
      console.error('加载数据资产失败:', error)
      message.error('加载数据资产失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const getAssetTypeText = (type: string) => {
    const typeMap: Record<string, string> = {
      database: '数据库',
      big_data_platform: '大数据平台',
      cloud_storage: '云存储',
      office_terminal: '办公终端',
      mobile_device: '移动设备',
      storage_medium: '存储介质',
    }
    return typeMap[type] || type
  }

  const columns = [
    {
      title: '资产代码',
      dataIndex: 'asset_code',
      key: 'asset_code',
    },
    {
      title: '资产名称',
      dataIndex: 'asset_name',
      key: 'asset_name',
    },
    {
      title: '资产类型',
      dataIndex: 'asset_type',
      key: 'asset_type',
      render: (type: string) => getAssetTypeText(type),
    },
    {
      title: 'IP地址',
      dataIndex: 'ip_address',
      key: 'ip_address',
    },
    {
      title: '端口',
      dataIndex: 'port',
      key: 'port',
    },
    {
      title: '分类分级',
      dataIndex: 'classification',
      key: 'classification',
      render: (classification: string) => (
        <Tag color={classification === '核心数据' ? 'red' : classification === '重要数据' ? 'orange' : 'default'}>
          {classification}
        </Tag>
      ),
    },
    {
      title: '敏感级别',
      dataIndex: 'sensitivity_level',
      key: 'sensitivity_level',
      render: (level: string) => (
        <Tag color={level === '高' ? 'red' : level === '中' ? 'orange' : 'green'}>
          {level}
        </Tag>
      ),
    },
    {
      title: '负责人',
      dataIndex: 'owner',
      key: 'owner',
    },
  ]

  return (
    <div>
      <h1>数据资产</h1>
      <Spin spinning={loading}>
        {/* 数据资产位置分布图 - 第一项内容 */}
        <AssetLocationMap assets={data} />
        
        {/* 数据资产列表 */}
        <Card>
          <Table columns={columns} dataSource={data} rowKey="id" pagination={{ pageSize: 10 }} />
        </Card>
      </Spin>
    </div>
  )
}

export default DataAssets


