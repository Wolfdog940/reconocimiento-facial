import { useState, useId } from "react";
import { Eye, EyeOff } from "lucide-react";
import Action from "../Action/Action";
import Field from "../Field/Field";
import "./PasswordField.css";
export default function PasswordField({ label, ...props }) {
  const [visible, toggle] = useState(false);
  const id = useId();
  const title = (visible ? "Ocultar" : "Mostrar") + " contraseña";
  return (
    <div className="password-field">
      <Field
        {...props}
        id={id}
        label={label}
        type={visible ? "text" : "password"}
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
      />
      <Action
        variant="icon"
        type="button"
        aria-controls={id}
        title={title}
        aria-label={
          props.name === "confirm" ? title + " de confirmación" : title
        }
        icon={visible ? EyeOff : Eye}
        onPointerDown={(e) => e.preventDefault()}
        onClick={() => toggle((v) => !v)}
      />
    </div>
  );
}
