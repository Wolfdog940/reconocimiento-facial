import { Search } from "lucide-react";
import Field from "../../../components/Field/Field";
export default function SearchPeople({ q, change }) {
  return (
    <div className="search">
      <Search />
      <Field
        aria-label="Buscar por nombre"
        type="search"
        maxLength={80}
        placeholder="Buscar por nombre"
        value={q}
        onChange={(e) => change(e.target.value)}
      />
    </div>
  );
}
