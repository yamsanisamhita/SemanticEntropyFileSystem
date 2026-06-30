import { useState, useEffect } from 'react'
import Graph from './components/Graph'
import Sidebar from './components/Sidebar'
import LoadingSpinner from './components/LoadingSpinner'
import ErrorMessage from './components/ErrorMessage'
import './App.css'

const API_BASE = 'http://localhost:8000'

function App() {
    const [graphData, setGraphData] = useState(null)
    const [selectedNode, setSelectedNode] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
    const [stats, setStats] = useState({ files_count: 0, clusters_count: 0 })

    useEffect(() => {
        fetchData()

        // WebSocket connection for real-time updates
        const ws = new WebSocket('ws://localhost:8000/ws')

        ws.onmessage = (event) => {
            const message = JSON.parse(event.data)
            console.log('WebSocket message:', message)

            if (message.type === 'clusters_updated' || message.type === 'file_added') {
                fetchData()
            }
        }

        ws.onerror = (error) => {
            console.error('WebSocket error:', error)
        }

        return () => {
            ws.close()
        }
    }, [])

    const fetchData = async () => {
        try {
            setLoading(true)
            setError(null)

            const [graphRes, statsRes] = await Promise.all([
                fetch(`${API_BASE}/graph`),
                fetch(`${API_BASE}/`)
            ])

            if (!graphRes.ok || !statsRes.ok) {
                throw new Error('Failed to fetch data')
            }

            const graphData = await graphRes.json()
            const statsData = await statsRes.json()

            setGraphData(graphData)
            setStats(statsData)
        } catch (err) {
            console.error('Error fetching data:', err)
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleNodeClick = (node) => {
        setSelectedNode(node)
    }

    const handleCloseSidebar = () => {
        setSelectedNode(null)
    }

    if (loading && !graphData) {
        return <LoadingSpinner />
    }

    if (error) {
        return <ErrorMessage message={error} onRetry={fetchData} />
    }

    return (
        <div className="app">
            <div className="header">
                <h1 className="title">🌌 Semantic Entropy File System</h1>
                <div className="stats">
                    <div className="stat-item">
                        <span className="stat-label">Files:</span>
                        <span className="stat-value">{stats.files_count}</span>
                    </div>
                    <div className="stat-item">
                        <span className="stat-label">Clusters:</span>
                        <span className="stat-value">{stats.clusters_count}</span>
                    </div>
                </div>
            </div>

            <Graph
                data={graphData}
                onNodeClick={handleNodeClick}
                selectedNode={selectedNode}
            />

            {selectedNode && (
                <Sidebar
                    node={selectedNode}
                    onClose={handleCloseSidebar}
                />
            )}
        </div>
    )
}

export default App
