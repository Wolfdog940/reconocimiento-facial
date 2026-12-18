import Panel from "../../../components/Panel/Panel";
import EmptyState from "../../../components/EmptyState/EmptyState";
import Counts from "../Counts/Counts";
import Expression from "../Expression/Expression";
import Action from "../../../components/Action/Action";
import { countFaces } from "../../services/counts";
import { ScanFace, ScanLine, Check, UserRound } from "lucide-react";
export default function Results({ faces, mode, totals, clear }) {
  const counts = totals ?? countFaces(faces);
  return (
    <Panel className="results">
      <h2>
        <ScanLine className="accent" />
        Detecciones <b>{counts.total}</b>
      </h2>
      <Counts counts={counts} live={mode === "live"} visible={faces.length} />
      {mode === "idle" && totals ? (
        <div className="grid gap-3 justify-items-center my-auto pt-6">
          <h3>Resumen de la sesión</h3>
          <Action variant="secondary" onClick={clear}>
            Borrar resumen
          </Action>
        </div>
      ) : !faces.length ? (
        <EmptyState
          icon={ScanFace}
          title={
            mode === "image" ? "Sin rostros en la imagen" : "Sin detecciones"
          }
          description={
            mode === "idle"
              ? "Inicia la cámara o carga una imagen para ver los resultados."
              : "Los rostros detectados aparecerán aquí."
          }
        />
      ) : (
        <ul>
          {faces.map((f) => (
            <li key={f.track}>
              <span className={f.known ? "ok" : ""}>
                {f.known ? <Check /> : <UserRound />}
              </span>
              <div>
                {f.name}
                <p>
                  Rostro {f.track}
                  {f.known && f.expression && (
                    <>
                      {" "}
                      · <Expression value={f.expression} />
                    </>
                  )}
                </p>
              </div>
              <strong>{f.score == null ? "—" : f.score.toFixed(3)}</strong>
            </li>
          ))}
          <li>
            <p>Similitud coseno · No es una probabilidad</p>
          </li>
        </ul>
      )}
    </Panel>
  );
}
