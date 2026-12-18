import Expression, { expressions } from "../Expression/Expression";
import "./Overlay.css";
export default function Overlay({ ratio, live, image, faces, video, onRatio }) {
  return (
    <div
      className="media"
      style={{
        aspectRatio: ratio,
        width: "min(100cqw," + 100 * ratio + "cqh)",
      }}
    >
      <video
        ref={video}
        muted
        playsInline
        style={{ visibility: live ? "visible" : "hidden" }}
      />
      {image && (
        <img
          src={image}
          alt="Imagen analizada"
          onLoad={(e) =>
            onRatio(e.target.naturalWidth / e.target.naturalHeight)
          }
        />
      )}
      {faces.map(
        ({ track, box: [x, y, w, h], known, name, score, expression }) => {
          const left = live ? 1 - x - w : x;
          return (
            <div
              key={track}
              role="group"
              aria-label={`Rostro ${track} de ${name}`}
              className={"box " + (known ? "known" : "")}
              style={{
                left: left * 100 + "%",
                top: y * 100 + "%",
                width: w * 100 + "%",
                height: h * 100 + "%",
              }}
            >
              <span
                className="face-name"
                style={{
                  top: y < 0.11 ? 0 : "-27px",
                  ...((live ? x < 0.3 : x > 0.6) ? { right: 0 } : { left: 0 }),
                }}
              >
                {name}
                {score != null ? " · " + score.toFixed(2) : ""}
              </span>
              {live && known && expressions.includes(expression) && (
                <span
                  className="face-expression"
                  style={{
                    "--face-center": (left + w / 2) * 100 + "cqw",
                    "--face-top": y * 100 + "cqh",
                  }}
                >
                  <Expression value={expression} />
                </span>
              )}
            </div>
          );
        },
      )}
    </div>
  );
}
