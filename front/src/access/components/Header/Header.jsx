import { Link, NavLink } from "react-router-dom";
import {
  ScanFace,
  ScanLine,
  UserRoundPlus,
  UsersRound,
  Sun,
  Moon,
  LockKeyhole,
  LogOut,
} from "lucide-react";
import AppHeader from "../../../components/AppHeader/AppHeader";
import Action from "../../../components/Action/Action";
import { applyTheme, useThemeStore } from "../../../store/theme";
import { home, registration, people } from "../../../router/paths";
export default function Header({ authenticated, onAccess }) {
  const light = useThemeStore((s) => s.mode === "light");
  return (
    <AppHeader
      brand={
        <Link className="brand" to={home}>
          <span>
            <ScanFace size={25} />
          </span>
          Iris
        </Link>
      }
      navigation={
        <>
          <NavLink to={home}>
            <ScanLine size={18} />
            Reconocimiento
          </NavLink>
          <NavLink to={registration}>
            <UserRoundPlus size={18} />
            Registrar
          </NavLink>
          <NavLink to={people}>
            <UsersRound size={18} />
            Personas
          </NavLink>
        </>
      }
    >
      <Action
        variant="icon"
        aria-label={light ? "Modo oscuro" : "Modo claro"}
        onClick={() => applyTheme(light ? "dark" : "light")}
        icon={light ? Moon : Sun}
      />
      <Action
        variant="icon"
        aria-label={
          authenticated ? "Cerrar sesión" : "Acceso de administración"
        }
        onClick={onAccess}
        icon={authenticated ? LogOut : LockKeyhole}
      />
    </AppHeader>
  );
}
