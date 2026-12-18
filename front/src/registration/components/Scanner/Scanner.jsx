import Action from "../../../components/Action/Action";
import Notice from "../../../components/Notice/Notice";
import Instructions from "../Instructions/Instructions";
import Consent from "../Consent/Consent";
import { useCameraStore } from "../../../store/camera";
import { reason } from "../../../components/Notice/reason";
import { useEffect, useRef, useState } from "react";
import { RotateCcw } from "lucide-react";
import { begin, capture, finish, cancel } from "../../services/scans";
import { getPerson } from "../../../people/services/people";
import { openCamera, frame, release } from "../../../services/camera";
import Dial from "../Dial/Dial";
import ScanForm from "../ScanForm/ScanForm";
import "../../styles/scan.css";
export default function Scanner({ target, exit, onComplete }) {
  const device = useCameraStore((s) => s.device);
  const [round, setRound] = useState(0),
    [scan, setScan] = useState(null),
    [error, setError] = useState(""),
    [name, setName] = useState("");
  const video = useRef(null),
    saved = useRef(false);
  useEffect(() => {
    if (!round) return;
    const ctrl = new AbortController();
    let stream,
      id,
      timer,
      ended = false;
    const active = () => !ctrl.signal.aborted;
    const abandon = () => {
      ctrl.abort();
      clearTimeout(timer);
      release(stream);
      if (id && !saved.current)
        cancel(id).catch((e) => {
          if (e.status !== 404) console.warn(e.code || e.name);
        });
    };
    const failed = (e) => {
      if (active()) {
        setError(reason(e));
        release(stream);
      }
    };
    async function next() {
      if (!active() || ended) return;
      try {
        const blob = await frame(video.current, true);
        const state = await capture(id, blob, ctrl.signal);
        if (!active()) return;
        if (state.phase === "done") {
          ended = true;
          release(stream);
          const done = await finish(id);
          if (active()) setScan(done);
          return;
        }
        setError("");
        setScan(state);
        timer = setTimeout(next, 16);
      } catch (e) {
        if (e.status === 429 && active()) {
          setError(reason(e));
          timer = setTimeout(next, 500);
        } else failed(e);
      }
    }
    async function init() {
      if (target) {
        const person = await getPerson(target);
        if (!active()) return;
        setName(person.name);
      }
      stream = await openCamera(device);
      if (!active()) {
        release(stream);
        return;
      }
      video.current.srcObject = stream;
      await video.current.play();
      if (!active()) return;
      stream.getVideoTracks()[0].onended = () => {
        ended = true;
        failed(
          new Error(
            "La cámara se ha desconectado. Vuelve a iniciar el escaneo.",
          ),
        );
      };
      const state = await begin(target);
      id = state.id;
      if (!active()) {
        await cancel(id);
        return;
      }
      setScan(state);
      next();
    }
    init().catch(failed);
    window.addEventListener("pagehide", abandon);
    return () => {
      window.removeEventListener("pagehide", abandon);
      abandon();
    };
  }, [round, target, device]);
  function repeat() {
    setScan(null);
    setError("");
    setRound((n) => n + 1);
  }
  const done = scan?.phase === "done",
    move = scan?.phase === "move";
  return (
    <>
      {!round ? (
        <Consent target={target} exit={exit} repeat={repeat} />
      ) : (
        <>
          <Instructions scan={scan} done={done} move={move} />
          <Dial scan={scan} video={video} />
          <Notice error={error} />
          {done ? (
            <ScanForm
              scan={scan}
              name={name}
              repeat={repeat}
              exit={exit}
              onSaved={() => {
                saved.current = true;
                onComplete();
              }}
            />
          ) : (
            <div className="flex items-center justify-center gap-5">
              <Action onClick={exit} variant="secondary">
                Cancelar
              </Action>
              {error && (
                <Action variant="primary" onClick={repeat}>
                  <RotateCcw />
                  Reintentar
                </Action>
              )}
            </div>
          )}
        </>
      )}
    </>
  );
}
