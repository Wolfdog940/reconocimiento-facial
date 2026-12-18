import "./CameraControls.css";
import { Camera, Video, ChevronDown, Square, X } from "lucide-react";
import Action from "../../../components/Action/Action";
export default function CameraControls({
  device,
  list,
  change,
  busy,
  live,
  image,
  start,
  stop,
}) {
  return (
    <div className="controls">
      <label className="select">
        <Camera />
        <select
          aria-label="Cámara"
          value={device}
          onChange={(e) => change(e.target.value)}
          disabled={busy}
        >
          <option value="">Predeterminada</option>
          {list
            .filter((d) => d.deviceId)
            .map((d, i) => (
              <option value={d.deviceId} key={d.deviceId}>
                {d.label || "Cámara " + (i + 1)}
              </option>
            ))}
        </select>
        <ChevronDown />
      </label>
      {live || busy ? (
        <Action variant="danger" onClick={stop} icon={Square}>
          Detener
        </Action>
      ) : image ? (
        <Action variant="secondary" onClick={stop} icon={X}>
          Cerrar imagen
        </Action>
      ) : (
        <Action onClick={start} icon={Video}>
          Iniciar cámara
        </Action>
      )}
    </div>
  );
}
