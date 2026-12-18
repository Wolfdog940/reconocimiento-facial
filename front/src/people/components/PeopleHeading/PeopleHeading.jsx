import { Link } from "react-router-dom";
import { UserRoundPlus } from "lucide-react";
import { registration } from "../../../router/paths";
import PageHeading from "../../../components/PageHeading/PageHeading";
import Action from "../../../components/Action/Action";
export default function PeopleHeading() {
  return (
    <PageHeading
      title="Personas"
      description="Los porcentajes muestran la frecuencia de cada expresión desde el último reinicio. No indican cómo se siente la persona."
    >
      <Action variant="btn" as={Link} to={registration} icon={UserRoundPlus}>
        Registrar rostro
      </Action>
    </PageHeading>
  );
}
