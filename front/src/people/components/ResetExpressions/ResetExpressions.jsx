import { useState } from "react";
import Action from "../../../components/Action/Action";
import Modal from "../../../components/Modal/Modal";
import Notice from "../../../components/Notice/Notice";
import { reason } from "../../../components/Notice/reason";
import { resetExpressions } from "../../services/people";

export default function ResetExpressions({ person, close, changed }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function reset() {
    setBusy(true);
    try {
      await resetExpressions(person.id);
      changed();
    } catch (e) {
      setError(reason(e));
      setBusy(false);
    }
  }

  return (
    <Modal titleId="resetTitle" close={close} busy={busy}>
      <div className="grid gap-5">
        <h2 id="resetTitle">¿Reiniciar estadísticas?</h2>
        <p>
          Se borrará el historial de expresiones de{" "}
          <strong>{person.name}</strong>. Su ficha y sus muestras faciales se
          conservarán. Esta acción no se puede deshacer.
        </p>
        <Notice error={error} />
        <div className="flex justify-end gap-3">
          <Action variant="secondary" disabled={busy} onClick={close}>
            Cancelar
          </Action>
          <Action variant="danger" disabled={busy} onClick={reset}>
            Reiniciar
          </Action>
        </div>
      </div>
    </Modal>
  );
}
