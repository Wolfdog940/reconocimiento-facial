import PageContainer from "../../../components/PageContainer/PageContainer";
import { useEffect, useState } from "react";
import { Outlet, useNavigate, useLocation } from "react-router-dom";
import { home } from "../../../router/paths";
import Notice from "../../../components/Notice/Notice";
import Header from "../Header/Header";
import Login from "../Login/Login";
import { session, logout } from "../../services/session";
import { reason } from "../../../components/Notice/reason";
export default function Access() {
  const [auth, setAuth] = useState(null),
    [action, setAction] = useState(null),
    [error, setError] = useState(""),
    [generation, reset] = useState(0);
  const navigate = useNavigate(),
    { pathname } = useLocation();
  useEffect(() => {
    setAction(null);
  }, [pathname]);
  useEffect(() => {
    const ctrl = new AbortController();
    session(ctrl.signal)
      .then((result) => {
        if (!ctrl.signal.aborted) setAuth(result);
      })
      .catch((e) => {
        if (!ctrl.signal.aborted) setError(reason(e));
      });
    function expired() {
      reset((n) => n + 1);
      setAuth({ configured: true, authenticated: false });
      session()
        .then(setAuth)
        .catch((e) => setError(reason(e)));
      setError("La sesión ha caducado. Vuelve a iniciar sesión.");
      navigate(home);
    }
    window.addEventListener("expired", expired);
    return () => {
      ctrl.abort();
      window.removeEventListener("expired", expired);
    };
  }, [navigate]);
  useEffect(() => {
    if (!auth?.authenticated) return;
    const ctrl = new AbortController();
    async function check() {
      try {
        const result = await session(ctrl.signal);
        if (!ctrl.signal.aborted && !result.authenticated)
          window.dispatchEvent(new Event("expired"));
      } catch (e) {
        if (!ctrl.signal.aborted) setError(reason(e));
      }
    }
    const timer = setInterval(check, 60000);
    window.addEventListener("focus", check);
    return () => {
      clearInterval(timer);
      window.removeEventListener("focus", check);
      ctrl.abort();
    };
  }, [auth?.authenticated]);
  function protect(fn) {
    if (auth?.authenticated) fn();
    else setAction(() => fn);
  }
  function complete(a) {
    setAuth(a);
    setAction(null);
    setError("");
    action?.();
  }
  function cancel() {
    setAction(null);
    navigate(home);
  }
  async function lock() {
    try {
      await logout();
      reset((n) => n + 1);
      setAuth({ authenticated: false, configured: true });
      navigate(home);
      setAuth(await session());
    } catch (e) {
      setError(reason(e));
    }
  }
  return (
    <>
      <Header
        authenticated={auth?.authenticated}
        onAccess={auth?.authenticated ? lock : () => protect(() => {})}
      />
      <Notice error={error} retry={() => location.reload()} />
      <PageContainer key={pathname + generation}>
        <Outlet context={{ auth, protect, complete, cancel }} />
      </PageContainer>
      {auth && !auth.authenticated && action && pathname === home && (
        <Login
          faceAvailable={auth.faceAvailable}
          setup={!auth.configured}
          cancel={cancel}
          done={complete}
        />
      )}
    </>
  );
}
