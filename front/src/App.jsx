import Router from "./router/Router";
import AppTheme from "./theme/AppTheme";
import { MotionConfig } from "framer-motion";
export default function App() {
  return (
    <AppTheme>
      <MotionConfig reducedMotion="user">
        <Router />
      </MotionConfig>
    </AppTheme>
  );
}
