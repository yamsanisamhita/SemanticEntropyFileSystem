import { motion } from 'framer-motion'
import './LoadingSpinner.css'

function LoadingSpinner() {
    return (
        <div className="loading-container">
            <motion.div
                className="loading-spinner"
                animate={{
                    rotate: 360,
                }}
                transition={{
                    duration: 1.5,
                    repeat: Infinity,
                    ease: 'linear',
                }}
            >
                <div className="spinner-ring"></div>
                <div className="spinner-ring"></div>
                <div className="spinner-ring"></div>
            </motion.div>
            <motion.div
                className="loading-text"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3 }}
            >
                Loading Semantic Universe...
            </motion.div>
        </div>
    )
}

export default LoadingSpinner
