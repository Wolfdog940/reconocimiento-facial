import { reason } from "../../../components/Notice/reason";
import Action from "../../../components/Action/Action";
import Modal from "../../../components/Modal/Modal";
import Notice from "../../../components/Notice/Notice";
import PasswordField from "../../../components/PasswordField/PasswordField";
import Field from "../../../components/Field/Field";
import { useState } from "react";
import { edit, remove } from "../../services/people";
export default function Edit({ person, deleting, close, changed }) {
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const [admin, setAdmin] = useState(Boolean(person.admin));
  const changedRole = admin !== Boolean(person.admin);
  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    try {
      if (deleting) await remove(person.id);
      else {
        const { person: name, password } = e.target.elements;
        await edit(
          person.id,
          name.value,
          changedRole ? admin : undefined,
          password?.value,
        );
      }
      changed();
    } catch (e) {
      setError(reason(e));
      setBusy(false);
    }
  }
  return (
    <Modal titleId="editTitle" busy={busy} close={close}>
      <form onSubmit={submit} className="grid gap-5">
        <h2 id="editTitle">
          {deleting ? "Eliminar persona" : "Editar persona"}
        </h2>
        {deleting ? (
          <p>
            Se eliminarán la ficha de {person.name}, su fotografía y todas sus
            muestras. Esta acción es irreversible.
          </p>
        ) : (
          <>
            <Field
              label="Nombre"
              name="person"
              required
              maxLength={80}
              defaultValue={person.name}
            />
            <Field
              label="Tipo de perfil"
              value={admin ? "admin" : "person"}
              onChange={(e) => setAdmin(e.target.value === "admin")}
              disabled={busy}
            >
              <option value="person">Persona</option>
              <option value="admin">Administrador</option>
            </Field>
            {changedRole && (
              <>
                <p>
                  {admin
                    ? "Podrá entrar con su cara y gestionar las fichas. Confirma que acepta este uso. Una cámara convencional puede ser vulnerable a suplantaciones con vídeo."
                    : "Se cerrarán sus sesiones faciales y se desactivará su acceso con cámara. Se conservará la ficha."}
                </p>
                <PasswordField
                  label="Contraseña de administración"
                  name="password"
                  autoComplete="current-password"
                  minLength={12}
                  maxLength={128}
                  required
                />
              </>
            )}
          </>
        )}
        <Notice error={error} />
        <div className="flex justify-end gap-3">
          <Action variant="secondary" type="button" onClick={close}>
            Cancelar
          </Action>
          <Action variant={deleting ? "danger" : "primary"} disabled={busy}>
            {deleting ? "Eliminar" : "Guardar"}
          </Action>
        </div>
      </form>
    </Modal>
  );
}
