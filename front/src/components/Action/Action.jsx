import "./Action.css";
export default function Action({
  as: Element = "button",
  variant = "primary",
  icon: Icon,
  children,
  ...props
}) {
  return (
    <Element className={variant} {...props}>
      {Icon && <Icon aria-hidden />}
      {children}
    </Element>
  );
}
