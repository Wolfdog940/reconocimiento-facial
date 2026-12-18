import "./EmptyState.css";
export default function EmptyState({ icon: Icon, title, description }) {
  return (
    <div className="empty">
      <Icon aria-hidden />
      <h3>{title}</h3>
      <p>{description}</p>
    </div>
  );
}
