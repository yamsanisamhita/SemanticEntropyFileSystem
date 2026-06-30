import { motion } from 'framer-motion'
import './ErrorMessage.css'

function ErrorMessage({ message, onRetry }) {
    return (
        <div className="error-container">
            <motion.div
                className="error-content"
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ duration: 0.4 }}
            >
                <div className="error-icon">⚠️</div>
                <div className="error-title">Connection Error</div>
                <div className="error-message">{message}</div>
                <div className="error-hint">
                    Make sure the backend is running at http://localhost:8000
                </div>
                <motion.button
                    className="retry-btn"
                    onClick={onRetry}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                >
                    Retry Connection
                </motion.button>
            </motion.div>
        </div>
    )
}

export default ErrorMessage
