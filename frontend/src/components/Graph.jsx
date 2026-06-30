import { useEffect, useRef, useState } from 'react'
import * as d3 from 'd3'
import { motion } from 'framer-motion'
import './Graph.css'

const CATEGORY_COLORS = {
    0: '#4da6ff',
    1: '#6366f1',
    2: '#8b5cf6',
    3: '#a855f7',
    4: '#10b981',
    5: '#06b6d4'
}

function Graph({ data, onNodeClick, selectedNode }) {
    const svgRef = useRef()
    const [hoveredNode, setHoveredNode] = useState(null)

    useEffect(() => {
        if (!data || !data.nodes || data.nodes.length === 0) return

        const svg = d3.select(svgRef.current)
        const width = window.innerWidth
        const height = window.innerHeight

        svg.selectAll('*').remove()

        const g = svg.append('g')

        // Zoom functionality
        const zoom = d3.zoom()
            .scaleExtent([0.3, 3])
            .on('zoom', (event) => {
                g.attr('transform', event.transform)
            })

        svg.call(zoom)

        // Transform data into hub-and-spoke structure
        const hubData = transformToHubSpoke(data, width, height)

        // Create defs for glows and gradients
        const defs = svg.append('defs')

        // Glow filter for ROOT
        const rootGlow = defs.append('filter')
            .attr('id', 'root-glow')
            .attr('x', '-50%')
            .attr('y', '-50%')
            .attr('width', '200%')
            .attr('height', '200%')

        rootGlow.append('feGaussianBlur')
            .attr('stdDeviation', '8')
            .attr('result', 'coloredBlur')

        const rootMerge = rootGlow.append('feMerge')
        rootMerge.append('feMergeNode').attr('in', 'coloredBlur')
        rootMerge.append('feMergeNode').attr('in', 'SourceGraphic')

        // Glow filter for categories
        const categoryGlow = defs.append('filter')
            .attr('id', 'category-glow')
            .attr('x', '-50%')
            .attr('y', '-50%')
            .attr('width', '200%')
            .attr('height', '200%')

        categoryGlow.append('feGaussianBlur')
            .attr('stdDeviation', '6')
            .attr('result', 'coloredBlur')

        const catMerge = categoryGlow.append('feMerge')
        catMerge.append('feMergeNode').attr('in', 'coloredBlur')
        catMerge.append('feMergeNode').attr('in', 'SourceGraphic')

        // Draw links (neural pathways)
        const linkGroup = g.append('g').attr('class', 'links')

        // ROOT to Category links
        hubData.categoryLinks.forEach(link => {
            const path = linkGroup.append('path')
                .attr('class', 'neural-link root-link')
                .attr('d', createCurvedPath(link.source, link.target))
                .attr('stroke', link.color)
                .attr('stroke-width', 3)
                .attr('fill', 'none')
                .attr('opacity', 0.6)

            // Animated shimmer particle
            const shimmer = linkGroup.append('circle')
                .attr('class', 'shimmer-particle')
                .attr('r', 3)
                .attr('fill', link.color)
                .attr('filter', 'url(#category-glow)')

            animateShimmer(shimmer, path.node())
        })

        // Category to File links
        hubData.fileLinks.forEach(link => {
            linkGroup.append('path')
                .attr('class', 'neural-link file-link')
                .attr('d', createCurvedPath(link.source, link.target))
                .attr('stroke', link.color)
                .attr('stroke-width', 1.5)
                .attr('fill', 'none')
                .attr('opacity', 0.4)
        })

        // Draw nodes
        const nodeGroup = g.append('g').attr('class', 'nodes')

        // ROOT node
        const rootNode = nodeGroup.append('g')
            .attr('class', 'root-node')
            .attr('transform', `translate(${hubData.root.x},${hubData.root.y})`)
            .style('cursor', 'pointer')

        rootNode.append('circle')
            .attr('r', 60)
            .attr('fill', '#4da6ff')
            .attr('filter', 'url(#root-glow)')
            .attr('class', 'pulsing')

        rootNode.append('text')
            .attr('y', 85)
            .attr('text-anchor', 'middle')
            .attr('class', 'root-label')
            .text('ROOT')

        // Category hub nodes
        hubData.categories.forEach(category => {
            const catNode = nodeGroup.append('g')
                .attr('class', 'category-node')
                .attr('transform', `translate(${category.x},${category.y})`)
                .style('cursor', 'pointer')
                .on('mouseenter', () => setHoveredNode(category))
                .on('mouseleave', () => setHoveredNode(null))

            catNode.append('circle')
                .attr('r', 40)
                .attr('fill', category.color)
                .attr('filter', 'url(#category-glow)')
                .attr('opacity', 0.9)

            catNode.append('text')
                .attr('y', 60)
                .attr('text-anchor', 'middle')
                .attr('class', 'category-label')
                .text(category.label)
        })

        // File leaf nodes
        hubData.files.forEach(file => {
            const fileNode = nodeGroup.append('g')
                .attr('class', 'file-node')
                .attr('transform', `translate(${file.x},${file.y})`)
                .style('cursor', 'pointer')
                .on('click', () => onNodeClick(file.originalData))
                .on('mouseenter', () => setHoveredNode(file))
                .on('mouseleave', () => setHoveredNode(null))

            // File icon (document shape)
            const iconGroup = fileNode.append('g')

            iconGroup.append('rect')
                .attr('x', -10)
                .attr('y', -12)
                .attr('width', 20)
                .attr('height', 24)
                .attr('rx', 2)
                .attr('fill', file.color)
                .attr('opacity', 0.8)

            iconGroup.append('rect')
                .attr('x', -10)
                .attr('y', -12)
                .attr('width', 20)
                .attr('height', 24)
                .attr('rx', 2)
                .attr('fill', 'none')
                .attr('stroke', file.color)
                .attr('stroke-width', 1.5)

            // File name
            fileNode.append('text')
                .attr('y', 25)
                .attr('text-anchor', 'middle')
                .attr('class', 'file-label')
                .text(truncateFilename(file.label))
        })

        // Fade-in animation
        g.style('opacity', 0)
            .transition()
            .duration(800)
            .style('opacity', 1)

    }, [data, onNodeClick])

    function transformToHubSpoke(data, width, height) {
        const centerX = width / 2
        const centerY = height / 2

        // Group files by cluster
        const clusterMap = {}
        data.nodes.forEach(node => {
            const clusterId = node.cluster ?? 0
            if (!clusterMap[clusterId]) {
                clusterMap[clusterId] = []
            }
            clusterMap[clusterId].push(node)
        })

        const clusterIds = Object.keys(clusterMap)
        const numCategories = clusterIds.length

        const categories = []
        const files = []
        const categoryLinks = []
        const fileLinks = []

        const categoryRadius = Math.min(width, height) * 0.25

        clusterIds.forEach((clusterId, index) => {
            const angle = (2 * Math.PI * index) / numCategories
            const catX = centerX + categoryRadius * Math.cos(angle)
            const catY = centerY + categoryRadius * Math.sin(angle)
            const color = CATEGORY_COLORS[index % Object.keys(CATEGORY_COLORS).length]

            const category = {
                id: `cluster-${clusterId}`,
                label: `CLUSTER ${clusterId}`,
                x: catX,
                y: catY,
                color: color,
                type: 'category'
            }

            categories.push(category)

            // Link from ROOT to category
            categoryLinks.push({
                source: { x: centerX, y: centerY },
                target: { x: catX, y: catY },
                color: color
            })

            // Arrange files around category
            const clusterFiles = clusterMap[clusterId]
            const fileRadius = 180 // Increased from 120 for more spacing
            const arcSpread = Math.PI * 0.66 // 120 degrees - wider spread

            clusterFiles.forEach((fileNode, fileIndex) => {
                const fileAngle = angle + (fileIndex / clusterFiles.length - 0.5) * arcSpread
                const fileX = catX + fileRadius * Math.cos(fileAngle)
                const fileY = catY + fileRadius * Math.sin(fileAngle)

                const file = {
                    id: fileNode.id,
                    label: fileNode.label,
                    x: fileX,
                    y: fileY,
                    color: lightenColor(color, 0.3),
                    type: 'file',
                    originalData: fileNode
                }

                files.push(file)

                // Link from category to file
                fileLinks.push({
                    source: { x: catX, y: catY },
                    target: { x: fileX, y: fileY },
                    color: color
                })
            })
        })

        return {
            root: { x: centerX, y: centerY },
            categories,
            files,
            categoryLinks,
            fileLinks
        }
    }

    function createCurvedPath(source, target) {
        const midX = (source.x + target.x) / 2
        const midY = (source.y + target.y) / 2
        const dx = target.x - source.x
        const dy = target.y - source.y
        const offset = Math.sqrt(dx * dx + dy * dy) * 0.15
        const controlX = midX - dy * offset / Math.sqrt(dx * dx + dy * dy)
        const controlY = midY + dx * offset / Math.sqrt(dx * dx + dy * dy)

        return `M ${source.x} ${source.y} Q ${controlX} ${controlY} ${target.x} ${target.y}`
    }

    function animateShimmer(circle, path) {
        const pathLength = path.getTotalLength()

        function animate() {
            circle
                .attr('opacity', 0)
                .transition()
                .duration(2000)
                .ease(d3.easeLinear)
                .attrTween('transform', () => {
                    return (t) => {
                        const point = path.getPointAtLength(t * pathLength)
                        return `translate(${point.x}, ${point.y})`
                    }
                })
                .attr('opacity', t => t < 0.1 || t > 0.9 ? 0 : 0.8)
                .on('end', animate)
        }

        animate()
    }

    function lightenColor(color, amount) {
        const hex = color.replace('#', '')
        const r = Math.min(255, parseInt(hex.substr(0, 2), 16) + amount * 255)
        const g = Math.min(255, parseInt(hex.substr(2, 2), 16) + amount * 255)
        const b = Math.min(255, parseInt(hex.substr(4, 2), 16) + amount * 255)
        return `rgb(${r}, ${g}, ${b})`
    }

    function truncateFilename(name, maxLength = 15) {
        if (name.length <= maxLength) return name
        const ext = name.split('.').pop()
        const nameWithoutExt = name.substring(0, name.lastIndexOf('.'))
        return nameWithoutExt.substring(0, maxLength - ext.length - 4) + '...' + ext
    }

    return (
        <div className="graph-container">
            <svg ref={svgRef} className="graph-svg" />

            {hoveredNode && hoveredNode.type === 'file' && (
                <motion.div
                    className="tooltip"
                    initial={{ opacity: 0, scale: 0.8 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.8 }}
                    style={{
                        position: 'fixed',
                        left: '50%',
                        top: '20px',
                        transform: 'translateX(-50%)',
                        pointerEvents: 'none'
                    }}
                >
                    <div className="tooltip-content">
                        <div className="tooltip-title">{hoveredNode.label}</div>
                    </div>
                </motion.div>
            )}

            {data && data.nodes && data.nodes.length === 0 && (
                <div className="empty-state">
                    <div className="empty-icon">📁</div>
                    <div className="empty-title">No Files Yet</div>
                    <div className="empty-text">Add PDF or TXT files to root/original_files/</div>
                </div>
            )}
        </div>
    )
}

export default Graph
