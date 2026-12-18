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
      {faces.map(({ track, box: [x, y, w, h], known, name, score }) => (
        <div
          key={track}
          className={"box " + (known ? "known" : "")}
          style={{
            left: (live ? 1 - x - w : x) * 100 + "%",
            top: y * 100 + "%",
            width: w * 100 + "%",
            height: h * 100 + "%",
          }}
        >
          <span
            style={{
              top: y < 0.11 ? 0 : "-27px",
              ...((live ? x < 0.3 : x > 0.6) ? { right: 0 } : { left: 0 }),
            }}
          >
            {name}
            {score != null ? " · " + score.toFixed(2) : ""}
          </span>
        </div>
      ))}
    </div>
  );
}
