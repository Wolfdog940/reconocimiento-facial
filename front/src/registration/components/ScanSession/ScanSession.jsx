import { useParams, useNavigate } from "react-router-dom";
import { home, people } from "../../../router/paths";
import Panel from "../../../components/Panel/Panel";
import Scanner from "../Scanner/Scanner";
export default function ScanSession() {
  const { target } = useParams(),
    navigate = useNavigate();
  return (
    <Panel className="scan">
      <Scanner
        key={target}
        target={target}
        exit={() => navigate(target ? people : home)}
        onComplete={() => navigate(people)}
      />
    </Panel>
  );
}
