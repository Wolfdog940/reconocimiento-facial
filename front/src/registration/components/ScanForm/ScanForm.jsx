import { reason } from "../../../components/Notice/reason";
import Action from "../../../components/Action/Action";
import Field from "../../../components/Field/Field";
import Notice from "../../../components/Notice/Notice";
import { useState } from "react";
import { save } from "../../services/scans";
export default function ScanForm({ scan, name, onSaved, exit, repeat }) {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    try {
      await save(scan.id, e.target.elements.person.value.trim());
      onSaved();
    } catch (e) {
      setError(reason(e));
      setBusy(false);
    }
  }
  return (
    <form onSubmit={submit} className="scanForm grid gap-4">
      <Field
        label="Nombre de la persona"
        required
        name="person"
        maxLength={80}
        defaultValue={name}
        autoFocus
      />
      <Notice error={error} />
      <Action disabled={busy} variant="primary">
        {busy ? "Guardando…" : "Guardar rostro"}
      </Action>
      <div className="flex justify-around">
        <Action variant="plain" type="button" disabled={busy} onClick={repeat}>
          Repetir
        </Action>
        <Action variant="plain" type="button" disabled={busy} onClick={exit}>
          Cancelar
        </Action>
      </div>
    </form>
  );
}
