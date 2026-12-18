import "./Mesh.css";
import { useEffect, useRef } from "react";
import { paint } from "./paint";
export default function Mesh({ busy }) {
  const ref = useRef(null);
  useEffect(() => {
    const ctx = ref.current?.getContext("2d");
    if (ctx) paint(ctx);
  }, []);
  return (
    <div className={"mesh " + (busy ? "busy" : "")} aria-hidden="true">
      <div className="reticle">
        <i />
        <i />
        <i />
        <i />
        <canvas ref={ref} width={760} height={850} />
        <div className="laser" />
      </div>
    </div>
  );
}
