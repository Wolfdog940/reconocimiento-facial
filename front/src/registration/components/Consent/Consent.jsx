import "./Consent.css";
import Action from "../../../components/Action/Action";
import { ShieldCheck, ArrowRight } from "lucide-react";
export default function Consent({ target, exit, repeat }) {
  return (
    <form
      className="consent"
      onSubmit={(e) => {
        e.preventDefault();
        repeat();
      }}
    >
      <div className="seal">
        <ShieldCheck />
      </div>
      <h1>{target ? "Repetir escaneo" : "Registro facial"}</h1>
      <p>
        Usaremos la cámara para guardar tu nombre, una foto frontal y los
        vectores que permiten reconocer tu rostro en este equipo. Cuando te
        reconozcamos, guardaremos también recuentos de expresiones faciales.
        Puedes reiniciar las estadísticas o eliminar tu ficha desde Personas.
      </p>
      {target && (
        <p>Al guardar, se sustituirán las muestras de la ficha actual.</p>
      )}
      <label>
        <input required type="checkbox" />
        Acepto el tratamiento de mis datos biométricos para el reconocimiento
        facial local.
      </label>
      <Action>
        Comenzar escaneo
        <ArrowRight />
      </Action>
      <Action variant="plain" type="button" onClick={exit}>
        Cancelar
      </Action>
    </form>
  );
}
