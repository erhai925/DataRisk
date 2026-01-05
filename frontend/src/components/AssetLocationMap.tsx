import React, { useMemo, useRef, useEffect } from 'react'
import { Card, Empty, Row, Col, Statistic, Tag } from 'antd'
import { DatabaseOutlined, CloudOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

interface AssetLocationMapProps {
  assets: any[]
}

const AssetLocationMap: React.FC<AssetLocationMapProps> = ({ assets }) => {
  const chartRef = useRef<any>(null)
  // 计算统计信息
  const stats = useMemo(() => {
    if (!assets || assets.length === 0) {
      return { totalLocations: 0, totalAssets: 0, byType: {} as Record<string, number> }
    }

    const locations = new Set<string>()
    const byType: Record<string, number> = {}

    assets.forEach((asset) => {
      const location = asset.ip_address || asset.host || '未知位置'
      locations.add(location)
      
      const type = asset.asset_type || 'unknown'
      byType[type] = (byType[type] || 0) + 1
    })

    return {
      totalLocations: locations.size,
      totalAssets: assets.length,
      byType,
    }
  }, [assets])

  // 按位置分组资产（用于 tooltip 显示）
  const locationGroups = useMemo(() => {
    const groups: Record<string, any[]> = {}
    assets.forEach((asset) => {
      const location = asset.ip_address || asset.host || '未知位置'
      if (!groups[location]) {
        groups[location] = []
      }
      groups[location].push(asset)
    })
    return groups
  }, [assets])

  const chartOption = useMemo(() => {
    if (!assets || assets.length === 0) {
      return null
    }

    // 按位置分组资产（IP地址或主机）
    const localLocationGroups: Record<string, any[]> = {}
    const nodes: any[] = []
    const links: any[] = []
    const nodeMap = new Map<string, number>()

    // 创建位置节点
    assets.forEach((asset) => {
      const location = asset.ip_address || asset.host || '未知位置'
      const locationKey = `location_${location}`
      
      if (!localLocationGroups[location]) {
        localLocationGroups[location] = []
      }
      localLocationGroups[location].push(asset)

      // 添加位置节点（如果不存在）
      if (!nodeMap.has(locationKey)) {
        const nodeIndex = nodes.length
        nodeMap.set(locationKey, nodeIndex)
        nodes.push({
          id: locationKey,
          name: location,
          category: 0, // 位置节点
          symbolSize: 70,
          itemStyle: {
            color: '#1890ff',
          },
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold',
            color: '#1890ff',
          },
        })
      }

      // 添加资产节点
      const assetKey = `asset_${asset.id}`
      const assetNodeIndex = nodes.length
      nodeMap.set(assetKey, assetNodeIndex)
      
      // 根据资产类型设置颜色
      const typeColors: Record<string, string> = {
        database: '#52c41a',
        big_data_platform: '#1890ff',
        cloud_storage: '#722ed1',
        office_terminal: '#fa8c16',
        mobile_device: '#eb2f96',
        storage_medium: '#13c2c2',
      }
      
      // 根据敏感级别设置边框颜色
      const sensitivityColors: Record<string, string> = {
        '高': '#ff4d4f',
        '中': '#faad14',
        '低': '#52c41a',
      }

      const assetTypeText: Record<string, string> = {
        database: '数据库',
        big_data_platform: '大数据平台',
        cloud_storage: '云存储',
        office_terminal: '办公终端',
        mobile_device: '移动设备',
        storage_medium: '存储介质',
      }

      // 根据资产数量调整节点大小
      const locationAssetCount = localLocationGroups[location]?.length || 1
      const nodeSize = 35 + Math.min(locationAssetCount * 2, 20)
      
      nodes.push({
        id: assetKey,
        name: asset.asset_name.length > 10 ? asset.asset_name.substring(0, 10) + '...' : asset.asset_name,
        category: 1, // 资产节点
        symbolSize: nodeSize,
        itemStyle: {
          color: typeColors[asset.asset_type] || '#d9d9d9',
          borderColor: sensitivityColors[asset.sensitivity_level] || '#d9d9d9',
          borderWidth: 3,
        },
        label: {
          show: true,
          fontSize: 11,
          color: '#333',
        },
        // 添加详细信息到 tooltip
        value: {
          name: asset.asset_name,
          type: assetTypeText[asset.asset_type] || asset.asset_type,
          code: asset.asset_code,
          port: asset.port,
          sensitivity: asset.sensitivity_level,
          classification: asset.classification,
          host: asset.host,
          database: asset.database_name,
        },
      })

      // 添加从位置到资产的连接
      const locationNodeIndex = nodeMap.get(locationKey)!
      links.push({
        source: locationNodeIndex,
        target: assetNodeIndex,
        lineStyle: {
          color: '#91cc75',
          width: 2,
        },
      })
    })

    return {
      title: {
        text: '数据资产位置分布图',
        left: 'center',
        textStyle: {
          fontSize: 18,
          fontWeight: 'bold',
        },
      },
      // 移除 grid 配置，graph 类型不需要 grid
      // 使用合适的边距确保图表充分利用容器
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        formatter: (params: any) => {
          if (params.dataType === 'node') {
            const data = params.data
            if (data.category === 0) {
              // 位置节点
              const locationAssets = locationGroups[data.name] || []
              return `
                <div style="padding: 10px; min-width: 200px;">
                  <div style="font-weight: bold; font-size: 14px; margin-bottom: 8px; color: #1890ff;">位置: ${data.name}</div>
                  <div style="margin-bottom: 4px;"><span style="color: #666;">资产数量:</span> ${locationAssets.length}</div>
                  ${locationAssets.length > 0 ? `<div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid #e8e8e8;">
                    <div style="color: #666; margin-bottom: 4px;">资产列表:</div>
                    ${locationAssets.slice(0, 5).map((asset: any) => `<div style="margin-bottom: 2px;">• ${asset.asset_name}</div>`).join('')}
                    ${locationAssets.length > 5 ? `<div style="color: #999; font-size: 12px;">... 还有 ${locationAssets.length - 5} 个资产</div>` : ''}
                  </div>` : ''}
                </div>
              `
            } else {
              // 资产节点
              const value = data.value || {}
              return `
                <div style="padding: 10px; min-width: 200px;">
                  <div style="font-weight: bold; font-size: 14px; margin-bottom: 8px; color: #1890ff;">${value.name || data.name}</div>
                  <div style="margin-bottom: 4px;"><span style="color: #666;">资产代码:</span> ${value.code || '-'}</div>
                  <div style="margin-bottom: 4px;"><span style="color: #666;">资产类型:</span> ${value.type || '-'}</div>
                  ${value.port ? `<div style="margin-bottom: 4px;"><span style="color: #666;">端口:</span> ${value.port}</div>` : ''}
                  ${value.host ? `<div style="margin-bottom: 4px;"><span style="color: #666;">主机:</span> ${value.host}</div>` : ''}
                  ${value.database ? `<div style="margin-bottom: 4px;"><span style="color: #666;">数据库:</span> ${value.database}</div>` : ''}
                  <div style="margin-bottom: 4px;"><span style="color: #666;">敏感级别:</span> <span style="color: ${value.sensitivity === '高' ? '#ff4d4f' : value.sensitivity === '中' ? '#faad14' : '#52c41a'}">${value.sensitivity || '-'}</span></div>
                  <div><span style="color: #666;">分类分级:</span> ${value.classification || '-'}</div>
                </div>
              `
            }
          }
          return ''
        },
      },
      legend: {
        data: ['位置', '数据资产'],
        bottom: 10,
      },
      series: [
        {
          type: 'graph',
          layout: 'force',
          data: nodes,
          links: links,
          categories: [
            {
              name: '位置',
              itemStyle: {
                color: '#1890ff',
              },
            },
            {
              name: '数据资产',
              itemStyle: {
                color: '#52c41a',
              },
            },
          ],
          roam: true,
          // 初始缩放级别，确保显示全局
          zoom: 1,
          // 限制缩放范围，确保始终能看到全局
          scaleLimit: {
            min: 0.15, // 最小缩放比例，确保能看到全局
            max: 5,    // 最大缩放比例，允许放大查看细节
          },
          // 初始中心位置，居中显示
          center: ['50%', '50%'],
          label: {
            show: true,
            position: 'right',
            formatter: '{b}',
            fontSize: 12,
          },
          labelLayout: {
            hideOverlap: true,
            // 标签布局优化
            moveOverlap: 'shiftX',
          },
          emphasis: {
            focus: 'adjacency',
            lineStyle: {
              width: 4,
            },
            // 高亮时保持全局视图
            scale: true,
          },
          force: {
            // 根据节点数量动态调整参数，确保节点分布合理且适应容器
            // 计算合适的排斥力，使节点分布更紧凑，适应窗口大小
            repulsion: Math.max(800, Math.min(assets.length * 50, 2500)),
            // 增加重力，使节点更靠近中心，适应容器大小
            gravity: 0.2,
            // 根据节点数量调整边长度，使布局更紧凑
            edgeLength: Math.max(50, Math.min(assets.length * 5, 180)),
            layoutAnimation: true,
            // 初始布局使用圆形布局，确保所有节点都在可视区域内
            initLayout: 'circular',
            // 增加布局迭代次数，确保布局稳定且紧凑
            layoutIterations: 200,
            // 防止节点重叠
            preventOverlap: true,
            // 设置初始温度，控制布局的初始状态
            initialTemp: 80,
            // 冷却因子，控制布局收敛速度
            cooling: 0.98,
            // 最小温度，控制布局停止条件
            minTemp: 0.05,
          },
          // 自动适应容器大小
          animation: true,
          animationDuration: 1000,
          animationEasing: 'cubicOut',
          lineStyle: {
            color: 'source',
            curveness: 0.3,
          },
        },
      ],
    }
  }, [assets, locationGroups])

  // 自动调整视图以显示所有节点
  useEffect(() => {
    if (chartRef.current && assets && assets.length > 0) {
      const chart = chartRef.current.getEchartsInstance()
      
      // 多次调整，确保布局稳定后显示全局视图
      const timers: ReturnType<typeof setTimeout>[] = []
      
      // 第一次调整：布局完成后
      timers.push(setTimeout(() => {
        try {
          chart.resize()
        } catch (error) {
          console.warn('自动调整视图失败:', error)
        }
      }, 1500))
      
      // 第二次调整：确保布局完全稳定
      timers.push(setTimeout(() => {
        try {
          chart.resize()
          // 尝试重置视图到全局
          const option = chart.getOption()
          if (option && (option as any).series && (option as any).series[0]) {
            // 触发重新布局，确保所有节点都在可视区域内
            chart.setOption({
              series: [{
                ...(option as any).series[0],
                // 重置缩放和位置
                zoom: 1,
              }]
            }, { notMerge: false })
          }
        } catch (error) {
          console.warn('自动调整视图失败:', error)
        }
      }, 2500))
      
      return () => {
        timers.forEach(timer => clearTimeout(timer))
      }
    }
  }, [assets])

  // 监听窗口大小变化，自动调整图表大小
  useEffect(() => {
    const handleResize = () => {
      if (chartRef.current) {
        const chart = chartRef.current.getEchartsInstance()
        chart.resize()
      }
    }

    window.addEventListener('resize', handleResize)
    return () => {
      window.removeEventListener('resize', handleResize)
    }
  }, [])

  if (!assets || assets.length === 0) {
    return (
      <Card>
        <Empty description="暂无数据资产" />
      </Card>
    )
  }

  if (!chartOption) {
    return (
      <Card>
        <Empty description="无法生成位置分布图" />
      </Card>
    )
  }

  const assetTypeText: Record<string, string> = {
    database: '数据库',
    big_data_platform: '大数据平台',
    cloud_storage: '云存储',
    office_terminal: '办公终端',
    mobile_device: '移动设备',
    storage_medium: '存储介质',
  }

  return (
    <Card 
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <DatabaseOutlined style={{ fontSize: 20, color: '#1890ff' }} />
          <span>数据资产位置分布图</span>
        </div>
      } 
      style={{ marginBottom: 24 }}
    >
      {/* 统计信息 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Statistic 
            title="资产总数" 
            value={stats.totalAssets} 
            prefix={<DatabaseOutlined />}
          />
        </Col>
        <Col span={6}>
          <Statistic 
            title="位置数量" 
            value={stats.totalLocations} 
            prefix={<CloudOutlined />}
          />
        </Col>
        <Col span={12}>
          <div style={{ paddingTop: 8 }}>
            <span style={{ marginRight: 8, color: '#666' }}>资产类型分布:</span>
            {Object.entries(stats.byType).map(([type, count]) => (
              <Tag key={type} color="blue" style={{ marginBottom: 4 }}>
                {assetTypeText[type] || type}: {count}
              </Tag>
            ))}
          </div>
        </Col>
      </Row>
      
      {/* 图表容器 - 使用响应式高度，自动适应窗口大小 */}
      <div 
        style={{ 
          width: '100%', 
          height: 'calc(100vh - 420px)', // 根据视口高度动态计算，减去页面其他元素高度
          minHeight: '500px',
          maxHeight: '900px',
          position: 'relative',
          overflow: 'hidden' // 防止内容溢出
        }}
      >
        <ReactECharts 
          ref={chartRef}
          option={chartOption} 
          style={{ width: '100%', height: '100%' }}
          opts={{ 
            renderer: 'canvas', 
            locale: 'ZH',
            // 启用自动调整大小
            width: 'auto',
            height: 'auto',
          }}
          onEvents={{
            finished: () => {
              // 图表渲染完成后，自动调整视图
              if (chartRef.current) {
                const chart = chartRef.current.getEchartsInstance()
                setTimeout(() => {
                  try {
                    // 触发图表重新计算尺寸，适应容器
                    chart.resize()
                    // 确保显示全局视图
                    const option = chart.getOption()
                    if (option && (option as any).series && (option as any).series[0]) {
                      chart.setOption({
                        series: [{
                          ...(option as any).series[0],
                          zoom: 1,
                        }]
                      }, { notMerge: false })
                    }
                  } catch (error) {
                    console.warn('自动调整视图失败:', error)
                  }
                }, 800)
              }
            },
          }}
        />
      </div>
    </Card>
  )
}

export default AssetLocationMap

