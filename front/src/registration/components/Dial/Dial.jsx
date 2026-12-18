import "./Dial.css";
import { motion } from "framer-motion";
import { Check } from "lucide-react";
export default function Dial({ scan, video }) {
  const completed = scan?.covered || [],
    total = scan?.total || 16,
    done = scan?.phase === "done";
  return (
    <>
      <div className={"dial " + (done ? "completed" : "")}>
        <video playsInline muted ref={video} />
        {done && <img src={scan.photo} alt="Fotografía frontal" />}
        <svg
          className="scan-ring"
          role="progressbar"
          aria-label="Cobertura angular"
          aria-valuenow={completed.length}
          aria-valuemax={total}
          viewBox="0 0 360 360"
        >
          {Array.from({ length: total * 6 }, (_, i) => {
            const s = Math.floor(i / 6),
              hit = completed.includes(s);
            return (
              <line
                key={i}
                x1={180}
                x2={180}
                y1={hit ? 5 : 10}
                y2={23}
                strokeWidth={4.6}
                strokeLinecap="round"
                stroke={
                  hit ? "#1cca7b" : scan?.active === s ? "#398dff" : "#a8b2c2"
                }
                transform={
                  "rotate(" + ((i - 2.5) * 360) / (total * 6) + " 180 180)"
                }
              />
            );
          })}
          {!done && scan?.angle != null && (
            <circle
              cx={180 + 143 * Math.sin((scan.angle * Math.PI) / 180)}
              cy={180 - 143 * Math.cos((scan.angle * Math.PI) / 180)}
              r={7}
              fill="#308dff"
              stroke="white"
              strokeWidth="2"
            />
          )}
        </svg>
        {done && (
          <motion.span initial={{ scale: 0 }} animate={{ scale: 1 }}>
            <Check />
          </motion.span>
        )}
      </div>
      {!done && (
        <p className="progress">
          {scan?.phase === "move"
            ? completed.length + " de " + total + " orientaciones"
            : "Posición frontal"}
        </p>
      )}
    </>
  );
}
