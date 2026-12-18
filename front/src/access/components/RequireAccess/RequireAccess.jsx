import { Outlet, useOutletContext } from "react-router-dom";
import Login from "../Login/Login";
export default function RequireAccess() {
  const access = useOutletContext();
  if (!access.auth) return null;
  if (!access.auth.authenticated)
    return (
      <Login
        setup={!access.auth.configured}
        faceAvailable={access.auth.faceAvailable}
        done={access.complete}
        cancel={access.cancel}
      />
    );
  return <Outlet context={access} />;
}
