import { useMemo, useLayoutEffect } from "react";
import { ThemeProvider, createTheme } from "@mui/material/styles";
import { useThemeStore } from "../store/theme";
import "./palette.css";
export default function AppTheme({ children }) {
  const mode = useThemeStore((s) => s.mode);
  useLayoutEffect(() => {
    document.documentElement.dataset.theme = mode;
  }, [mode]);
  const theme = useMemo(
    () =>
      createTheme({
        palette: {
          mode,
          primary: { main: mode === "dark" ? "#70afff" : "#0565eb" },
          background: { paper: mode === "dark" ? "#161d2a" : "#ffffff" },
        },
        shape: { borderRadius: 12 },
        typography: {
          fontFamily: '-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif',
        },
      }),
    [mode],
  );
  return <ThemeProvider theme={theme}>{children}</ThemeProvider>;
}
