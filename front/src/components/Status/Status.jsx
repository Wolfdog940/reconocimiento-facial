import "./Status.css";
export default function Status({ color = "", children, className = "" }) {
  return (
    <span className={"status " + className}>
      <i className={color} />
      {children}
    </span>
  );
}
