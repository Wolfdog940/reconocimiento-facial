import { reason } from "../../../components/Notice/reason";
import Action from "../../../components/Action/Action";
import Modal from "../../../components/Modal/Modal";
import Notice from "../../../components/Notice/Notice";
import PasswordField from "../../../components/PasswordField/PasswordField";
import { useState } from "react";
import FaceLogin from "../FaceLogin/FaceLogin";
import { LockKeyhole, X, ScanFace } from "lucide-react";
import { unlock } from "../../services/session";
export default function Login({ setup, cancel, done, faceAvailable }) {
  const [facial, setFacial] = useState(false);
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault();
    const { password, confirm } = e.target.elements;
    if (setup && password.value !== confirm.value) {
      setError("Las contraseñas no coinciden.");
      return;
    }
    setBusy(true);
    try {
      done(await unlock(password.value, setup));
    } catch (e) {
      setError(reason(e));
      setBusy(false);
    }
  }
  return (
    <Modal titleId="access" busy={busy} close={cancel}>
      {facial ? (
        <FaceLogin done={done} back={() => setFacial(false)} />
      ) : (
        <form onSubmit={submit} className="grid gap-4">
          <div className="flex justify-between items-center">
            <LockKeyhole className="accent" />
            <Action
              type="button"
              variant="icon"
              aria-label="Cancelar"
              onClick={cancel}
            >
              <X />
            </Action>
          </div>
          <h2 id="access">
            {setup ? "Configura el acceso local" : "Acceso privado"}
          </h2>
          {!setup && faceAvailable && (
            <>
              <Action
                type="button"
                disabled={busy}
                icon={ScanFace}
                onClick={() => {
                  setError("");
                  setFacial(true);
                }}
              >
                Entrar con mi cara
              </Action>
              <p>
                Al pulsar aceptas verificar tu rostro en el equipo local. Las
                imágenes de acceso se descartan.
              </p>
            </>
          )}
          <p>
            {setup
              ? "Crea la contraseña de administración de este equipo. Usa al menos 12 caracteres."
              : "Introduce la contraseña de administración para continuar."}
          </p>
          <PasswordField
            label="Contraseña"
            autoFocus={!faceAvailable}
            autoComplete={setup ? "new-password" : "current-password"}
            name="password"
            minLength={12}
            maxLength={128}
            required
          />
          {setup && (
            <PasswordField
              label="Repetir contraseña"
              name="confirm"
              autoComplete="new-password"
              required
            />
          )}
          <Notice error={error} />
          <Action disabled={busy} variant="primary">
            {busy ? "Verificando…" : setup ? "Crear contraseña" : "Entrar"}
          </Action>
          {!setup && !faceAvailable && (
            <p>
              Para activar el acceso facial, edita el tipo de perfil en Personas
              y elige Administrador.
            </p>
          )}
        </form>
      )}
    </Modal>
  );
}
