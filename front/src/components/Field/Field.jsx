import "./Field.css";
export default function Field({ label, children, ...props }) {
  return (
    <label className="field">
      {label}
      {children ? <select {...props}>{children}</select> : <input {...props} />}
    </label>
  );
}
