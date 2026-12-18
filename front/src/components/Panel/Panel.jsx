import "./Panel.css";
export default function Panel({
  as: Element = "section",
  className = "",
  children,
  ...props
}) {
  return (
    <Element {...props} className={"panel " + className}>
      {children}
    </Element>
  );
}
