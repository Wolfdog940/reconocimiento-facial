import { useEffect, useRef, useState } from "react";
import Action from "../../../components/Action/Action";
import Notice from "../../../components/Notice/Notice";
import { reason } from "../../../components/Notice/reason";
import { useCameraStore } from "../../../store/camera";
import { startVerification } from "../../services/faceCamera";
import "./FaceLogin.css";

export default function FaceLogin({ done, back }) {
  const video = useRef(null);
  const device = useCameraStore((s) => s.device);
  const [progress, report] = useState(null);
  const [error, setError] = useState("");
  const [attempt, retry] = useState(0);
  useEffect(
    () =>
      startVerification(video.current, device, report, done, (e) =>
        setError(reason(e)),
      ),
    [device, done, attempt],
  );
  return (
    <section className="grid gap-4 text-center">
      <h2 id="access">Acceso facial</h2>
      <video
        className="login-camera"
        hidden={!!error}
        autoPlay
        muted
        playsInline
        ref={video}
        aria-label="Vista de la cámara"
      />
      {error ? (
        <Notice
          error={error}
          retry={() => {
            report(null);
            setError("");
            retry((n) => n + 1);
          }}
        />
      ) : (
        <div aria-live="polite">
          <strong>{progress?.hint ?? "Abriendo la cámara…"}</strong>
          {progress && (
            <p>
              Paso {progress.step + 1} de {progress.total}
            </p>
          )}
        </div>
      )}
      <Action variant="secondary" onClick={back}>
        Usar contraseña
      </Action>
    </section>
  );
}
