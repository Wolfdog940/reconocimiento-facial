import { UsersRound } from "lucide-react";
import EmptyState from "../../../components/EmptyState/EmptyState";
import Person from "../Person/Person";
import Pagination from "../Pagination/Pagination";
export default function PeopleList({ data, page, q, select, setPage }) {
  if (!data) return <p role="status">Cargando…</p>;
  if (!data.total)
    return (
      <EmptyState
        icon={UsersRound}
        title={q ? "Sin coincidencias" : "Aún no hay personas"}
        description={
          q
            ? "Prueba con otro nombre."
            : "Los rostros registrados aparecerán aquí."
        }
      />
    );
  return (
    <>
      {data.items.map((person) => (
        <Person key={person.id} person={person} select={select} />
      ))}
      <Pagination total={data.total} page={page} change={setPage} />
    </>
  );
}
