export default function Instructions({ scan, done, move }) {
  return (
    <>
      {" "}
      <h1>
        {done
          ? "Escaneo facial completado"
          : move
            ? "Mueve lentamente la cabeza formando un círculo"
            : "Coloca tu cara dentro del círculo"}
      </h1>
      <p aria-live="polite">
        {done
          ? "Comprueba la fotografía y confirma el nombre."
          : scan?.hint &&
              scan.hint !== "Coloca tu cara dentro del círculo" &&
              scan.hint !== "Mueve lentamente la cabeza formando un círculo"
            ? scan.hint
            : move
              ? "Sigue las marcas grises con la nariz."
              : "Mira al frente y mantén el rostro visible."}
      </p>
    </>
  );
}
