import { useRef } from "react";
import { Maximize2 } from "lucide-react";
import Status from "../../../components/Status/Status";
import Action from "../../../components/Action/Action";
import Mesh from "../Mesh/Mesh";
import Overlay from "../Overlay/Overlay";
const labels = {
  idle: "Cámara inactiva",
  live: "En directo",
  loading: "Analizando…",
  opening: "Conectando…",
  image: "Imagen",
};
export default function Preview({
  video,
  mode,
  ratio,
  live,
  image,
  faces,
  onRatio,
  busy,
  onError,
}) {
  const stage = useRef(null);
  async function expand() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await stage.current.requestFullscreen();
    } catch {
      onError("El navegador no permite la pantalla completa.");
    }
  }
  return (
    <div className="stage" ref={stage}>
      <Status color={live ? "green" : ""} className="badge">
        {labels[mode]}
      </Status>
      <Action
        variant="expand"
        aria-label="Pantalla completa"
        onClick={expand}
        icon={Maximize2}
      />
      {!image && !live && <Mesh busy={busy} />}
      <Overlay
        video={video}
        ratio={ratio}
        live={live}
        image={image}
        faces={faces}
        onRatio={onRatio}
      />
    </div>
  );
}
