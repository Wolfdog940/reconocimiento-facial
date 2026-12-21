import { reason } from "../../../components/Notice/reason";
import { useEffect, useState } from "react";
import { Cpu } from "lucide-react";
import Panel from "../../../components/Panel/Panel";
import Status from "../../../components/Status/Status";
import Notice from "../../../components/Notice/Notice";
import { health, events } from "../../services/health";
export default function EngineStatus({ authenticated, latency, onSystem }) {
  const [system, setSystem] = useState(null),
    [error, setError] = useState("");
  useEffect(() => {
    const ctrl = new AbortController();
    let receivedEvent = false;
    function update(data) {
      if (ctrl.signal.aborted) return;
      const current = data.ok ? data : null;
      setSystem(current);
      onSystem?.(current);
      setError(data.detail || "");
    }
    health(ctrl.signal)
      .then((data) => {
        if (!receivedEvent) update(data);
      })
      .catch((e) => {
        if (!receivedEvent) update({ detail: reason(e) });
      });
    const source = authenticated ? events() : null;
    source?.addEventListener("health", (e) => {
      receivedEvent = true;
      update(JSON.parse(e.data));
    });
    if (source)
      source.onerror = () =>
        update({ detail: "Conexión interrumpida. Reconectando…" });
    return () => {
      ctrl.abort();
      source?.close();
    };
  }, [authenticated, onSystem]);
  return (
    <Panel className="engine">
      <h2>
        <Cpu className="accent" />
        Motor facial
        <small>
          <Status color={system ? "green" : ""}>
            {system ? "En línea" : "Sin conexión"}
          </Status>
        </small>
      </h2>
      <Notice error={error} />
      <dl>
        <div>
          <dt>Perfil</dt>
          <dd>
            {system
              ? (system.provider.includes("CUDA") ? "GPU" : "CPU") +
                " · " +
                {
                  light: "Ligero",
                  balanced: "Equilibrado",
                  top: "Alto rendimiento",
                }[system.profile]
              : "—"}
          </dd>
        </div>
        <div>
          <dt>Umbral de similitud</dt>
          <dd>{system?.threshold?.toFixed(2) ?? "—"}</dd>
        </div>
        {latency != null && (
          <div>
            <dt>Latencia</dt>
            <dd>{latency} ms</dd>
          </div>
        )}
      </dl>
    </Panel>
  );
}
