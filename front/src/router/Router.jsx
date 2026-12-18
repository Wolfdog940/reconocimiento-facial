import { HashRouter, Routes, Route, Navigate } from "react-router-dom";
import { home, people, registration } from "./paths";
import Access from "../access/components/Access/Access";
import RequireAccess from "../access/components/RequireAccess/RequireAccess";
import RecognitionPage from "../recognition/pages/RecognitionPage";
import ScanPage from "../registration/pages/ScanPage";
import PeoplePage from "../people/pages/PeoplePage";
export default function Router() {
  return (
    <HashRouter>
      <Routes>
        <Route element={<Access />}>
          <Route path={home} element={<RecognitionPage />} />
          <Route element={<RequireAccess />}>
            <Route path={registration + "/:target?"} element={<ScanPage />} />
            <Route path={people} element={<PeoplePage />} />
          </Route>
          <Route path="*" element={<Navigate to={home} replace />} />
        </Route>
      </Routes>
    </HashRouter>
  );
}
