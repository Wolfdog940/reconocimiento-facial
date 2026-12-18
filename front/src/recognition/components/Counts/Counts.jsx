import Status from "../../../components/Status/Status";
export default function Counts({ counts, live, visible }) {
  return (
    <>
      <div
        className="metrics"
        role="group"
        aria-label="Recuento de detecciones"
      >
        <div>
          <strong aria-label="Reconocidos">{counts.known}</strong>
          <p>
            <Status color="green">Reconocidos</Status>
          </p>
        </div>
        <div>
          <strong aria-label="Desconocidos">{counts.unknown}</strong>
          <p>
            <Status color="amber">Desconocidos</Status>
          </p>
        </div>
      </div>
      {live && (
        <p className="mt-3 text-center text-xs">
          Total de la sesión · {visible} en cámara ahora
        </p>
      )}
    </>
  );
}
