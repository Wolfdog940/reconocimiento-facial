import { RotateCcw } from "lucide-react";
import Action from "../../../components/Action/Action";
import Expression, {
  expressions,
} from "../../../recognition/components/Expression/Expression";
import "./ExpressionStats.css";

const percentage = new Intl.NumberFormat("es-ES", {
  style: "percent",
  maximumFractionDigits: 1,
});

export default function ExpressionStats({ person, reset }) {
  const counts = person.expressions ?? {};
  const total = expressions.reduce((sum, key) => sum + (counts[key] ?? 0), 0);
  return (
    <section
      className="expression-stats"
      aria-label={"Expresiones de " + person.name}
    >
      <div className="expression-heading">
        <h4>Expresiones</h4>
        <span>
          {total === 0
            ? "Sin detecciones"
            : total === 1
              ? "1 detección"
              : total.toLocaleString("es-ES") + " detecciones"}
        </span>
        <Action
          variant="icon"
          title="Reiniciar estadísticas de expresiones"
          aria-label={"Reiniciar estadísticas de " + person.name}
          icon={RotateCcw}
          onClick={reset}
          disabled={!total}
        />
      </div>
      <dl>
        {expressions.map((key) => {
          const count = counts[key] ?? 0;
          const share = total ? count / total : 0;
          return (
            <div
              key={key}
              title={total ? count + " de " + total : "Sin detecciones"}
            >
              <dt>
                <Expression value={key} />
              </dt>
              <dd>
                {total ? percentage.format(share) : "—"}
                <span aria-hidden="true" style={{ width: share * 100 + "%" }} />
              </dd>
            </div>
          );
        })}
      </dl>
    </section>
  );
}
