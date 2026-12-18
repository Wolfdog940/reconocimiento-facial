import "./AppHeader.css";
export default function AppHeader({ brand, navigation, children }) {
  return (
    <header className="top">
      <div className="bar">
        {brand}
        <nav aria-label="Principal">{navigation}</nav>
        <div className="flex items-center gap-2">{children}</div>
      </div>
    </header>
  );
}
