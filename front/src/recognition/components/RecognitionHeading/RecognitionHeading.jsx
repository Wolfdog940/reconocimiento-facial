import { useRef } from "react";
import { Upload } from "lucide-react";
import PageHeading from "../../../components/PageHeading/PageHeading";
import Action from "../../../components/Action/Action";
export default function RecognitionHeading({ choose }) {
  const file = useRef(null);
  return (
    <PageHeading
      title="Reconocimiento facial"
      description="Identifica rostros en tiempo real o analiza una imagen."
    >
      <input
        ref={file}
        type="file"
        hidden
        accept="image/jpeg,image/png,image/webp"
        aria-label="Archivo de imagen"
        onChange={(e) => {
          const f = e.target.files[0];
          e.target.value = "";
          if (f) choose(f);
        }}
      />
      <Action
        variant="secondary"
        onClick={() => file.current.click()}
        icon={Upload}
      >
        Cargar imagen
      </Action>
    </PageHeading>
  );
}
