import { Link } from "react-router-dom";
import { Pencil, Trash2, ScanFace } from "lucide-react";
import { rescan } from "../../../router/paths";
import Status from "../../../components/Status/Status";
import Action from "../../../components/Action/Action";
import ExpressionStats from "../ExpressionStats/ExpressionStats";
export default function Person({ person: p, select }) {
  return (
    <article>
      <img src={p.photo} alt={"Rostro de " + p.name} />
      <div>
        <h3>{p.name}</h3>
        <Status color={p.admin ? "green" : ""}>
          {p.admin ? "Administrador" : "Persona"}
        </Status>
        <p>
          {p.samples} {p.samples === 1 ? "muestra" : "muestras"} · Calidad{" "}
          {Math.round(p.quality * 100)} % · Cobertura {p.coverage}/{p.total}
        </p>
      </div>
      <div className="person-actions flex gap-2">
        <Action
          variant="icon"
          title="Editar nombre y tipo de perfil"
          aria-label={"Editar " + p.name}
          onClick={() => select({ person: p })}
          icon={Pencil}
        />
        <Action
          variant="icon"
          as={Link}
          to={rescan(p.id)}
          aria-label={"Repetir escaneo de " + p.name}
          icon={ScanFace}
        />
        <Action
          aria-label={"Eliminar " + p.name}
          variant="icon"
          onClick={() => select({ person: p, deleting: true })}
          icon={Trash2}
        />
      </div>
      <ExpressionStats
        person={p}
        reset={() => select({ person: p, resetting: true })}
      />
    </article>
  );
}
