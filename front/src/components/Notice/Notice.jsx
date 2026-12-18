import "./Notice.css";
export default function Notice({ error, retry }) {
  if (!error) return null;
  return (
    <div role="alert">
      {error}
      {retry && (
        <button type="button" onClick={retry}>
          Reintentar
        </button>
      )}
    </div>
  );
}
