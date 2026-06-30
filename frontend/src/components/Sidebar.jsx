import { motion } from 'framer-motion'
import './Sidebar.css'

function Sidebar({ node, onClose }) {
    return (
        <motion.div
            className="sidebar"
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
        >
            <div className="sidebar-header">
                <h2 className="sidebar-title">File Details</h2>
                <button className="close-btn" onClick={onClose}>
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <line x1="18" y1="6" x2="6" y2="18" />
                        <line x1="6" y1="6" x2="18" y2="18" />
                    </svg>
                </button>
            </div>

            <div className="sidebar-content">
                <div className="info-section">
                    <div className="info-label">File Name</div>
                    <div className="info-value filename">{node.label}</div>
                </div>

                <div className="info-section">
                    <div className="info-label">File ID</div>
                    <div className="info-value mono">{node.id}</div>
                </div>

                <div className="info-grid">
                    <div className="info-card">
                        <div className="info-card-label">Cluster</div>
                        <div className="info-card-value cluster">
                            {node.cluster !== null && node.cluster !== undefined ? node.cluster : 'N/A'}
                        </div>
                    </div>

                    <div className="info-card">
                        <div className="info-card-label">Entropy</div>
                        <div className="info-card-value entropy">
                            {(node.entropy || 0).toFixed(3)}
                        </div>
                    </div>

                    <div className="info-card">
                        <div className="info-card-label">Centrality</div>
                        <div className="info-card-value centrality">
                            {(node.centrality || 0).toFixed(3)}
                        </div>
                    </div>
                </div>

                {node.entropy > 0.7 && (
                    <div className="bridge-badge">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
                            <line x1="12" y1="9" x2="12" y2="13" />
                            <line x1="12" y1="17" x2="12.01" y2="17" />
                        </svg>
                        <span>Bridge File</span>
                    </div>
                )}

                <div className="info-section">
                    <div className="info-label">Status</div>
                    <div className="status-indicator">
                        <div className="status-dot"></div>
                        <span>Active</span>
                    </div>
                </div>
            </div>
        </motion.div>
    )
}

export default Sidebar
