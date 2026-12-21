import Panel from "../../../components/Panel/Panel";
import Notice from "../../../components/Notice/Notice";
import Results from "../Results/Results";
import RecognitionHeading from "../RecognitionHeading/RecognitionHeading";
import Preview from "../Preview/Preview";
import CameraControls from "../CameraControls/CameraControls";
import EngineStatus from "../EngineStatus/EngineStatus";
import { useOutletContext } from "react-router-dom";
import { useCameraStore } from "../../../store/camera";
import { reason } from "../../../components/Notice/reason";
import { useCallback, useEffect, useRef, useState } from "react";
import { openCamera, devices, release } from "../../../services/camera";
import { analyze, streamVideo } from "../../services/recognize";

import "../../styles/recognition.css";
export default function Recognition() {
  const { protect, auth } = useOutletContext();
  const [list, setList] = useState([]),
    device = useCameraStore((s) => s.device),
    setDevice = useCameraStore((s) => s.setDevice);
  const [mode, setMode] = useState("idle"),
    [faces, setFaces] = useState([]),
    [totals, setTotals] = useState(null),
    [image, setImage] = useState("");
  const [ratio, setRatio] = useState(16 / 9),
    [latency, setLatency] = useState(null),
    [error, setError] = useState("");
  const video = useRef(null),
    engine = useRef(null),
    dispose = useRef(() => {}),
    epoch = useRef(0);
  const updateEngine = useCallback((system) => {
    engine.current = system;
  }, []);
  useEffect(() => {
    const generation = epoch;
    const refresh = () =>
      devices()
        .then(setList)
        .catch((e) => setError(reason(e)));
    refresh();
    navigator.mediaDevices?.addEventListener?.("devicechange", refresh);
    return () => {
      generation.current++;
      dispose.current();
      navigator.mediaDevices?.removeEventListener?.("devicechange", refresh);
    };
  }, []);
  function stop(keepTotals = false) {
    if (!keepTotals) setTotals(null);
    epoch.current++;
    dispose.current();
    dispose.current = () => {};
    setMode("idle");
    setFaces([]);
    setLatency(null);
    setImage("");
    setError("");
  }
  async function start(id) {
    stop();
    setMode("opening");
    const task = epoch.current;
    try {
      const stream = await openCamera(id);
      if (task !== epoch.current) {
        release(stream);
        return;
      }
      let disconnect;
      const el = video.current;
      dispose.current = () => {
        disconnect?.();
        release(stream);
        el.srcObject = null;
      };
      stream.getVideoTracks()[0].onended = () => {
        if (task === epoch.current) {
          stop();
          setError("Se ha desconectado la cámara.");
        }
      };
      el.srcObject = stream;
      await el.play();
      if (task !== epoch.current) return;
      setMode("live");
      setRatio(el.videoWidth / el.videoHeight);
      devices()
        .then(setList)
        .catch((e) => setError(reason(e)));
      disconnect = streamVideo(
        el,
        (results, ms, counts) => {
          if (task !== epoch.current) return;
          setTotals(counts);
          setFaces(results);
          setLatency(ms);
          setError("");
        },
        (e) => setError(reason(e)),
        () => engine.current,
      );
    } catch (e) {
      if (task === epoch.current) {
        stop();
        setError(reason(e));
      }
    }
  }
  async function upload(item) {
    stop();
    if (!item) return;
    const task = epoch.current;
    setMode("loading");
    const ctrl = new AbortController(),
      url = URL.createObjectURL(item);
    dispose.current = () => {
      ctrl.abort();
      URL.revokeObjectURL(url);
    };
    try {
      const t = performance.now();
      const data = await analyze(item, ctrl.signal);
      if (task !== epoch.current) return;
      setLatency(Math.round(performance.now() - t));
      setImage(url);
      setFaces(data.faces);
      setMode("image");
    } catch (e) {
      if (task === epoch.current) {
        stop();
        setError(reason(e));
      }
    }
  }
  const busy = mode === "opening" || mode === "loading",
    live = mode === "live";

  function change(id) {
    setDevice(id);
    if (live) start(id);
  }
  return (
    <>
      <RecognitionHeading choose={(f) => protect(() => upload(f))} />
      <Notice error={error} />
      <div className="workspace">
        <Panel className="viewer">
          <Preview
            video={video}
            mode={mode}
            ratio={ratio}
            live={live}
            image={image}
            faces={faces}
            onRatio={setRatio}
            busy={busy}
            onError={setError}
          />
          <CameraControls
            device={device}
            list={list}
            change={change}
            busy={busy}
            live={live}
            image={image}
            start={() => protect(() => start(device))}
            stop={() => stop(live)}
          />
        </Panel>
        <aside>
          <Results
            faces={faces}
            mode={mode}
            totals={totals}
            clear={() => setTotals(null)}
          />
          <EngineStatus
            authenticated={auth?.authenticated}
            latency={latency}
            onSystem={updateEngine}
          />
        </aside>
      </div>
    </>
  );
}
