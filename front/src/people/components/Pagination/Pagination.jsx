import Action from "../../../components/Action/Action";
export default function Pagination({ total, page, change }) {
  return (
    <div className="flex justify-between items-center mt-5">
      <p>
        {total} {total === 1 ? "persona" : "personas"}
      </p>
      {page > 1 && (
        <Action variant="secondary" onClick={() => change(page - 1)}>
          Anterior
        </Action>
      )}
      {page * 12 < total && (
        <Action variant="secondary" onClick={() => change(page + 1)}>
          Siguiente
        </Action>
      )}
    </div>
  );
}
