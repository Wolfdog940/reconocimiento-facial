import { motion } from "framer-motion";
import "./PageContainer.css";
export default function PageContainer({ children }) {
  return (
    <motion.main
      initial={{ opacity: 0, y: 5 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.18 }}
    >
      {children}
    </motion.main>
  );
}
