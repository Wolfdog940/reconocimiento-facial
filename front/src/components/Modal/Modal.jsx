import Dialog from "@mui/material/Dialog";
import "./Modal.css";
export default function Modal({ titleId, close, children, busy = false }) {
  return (
    <Dialog
      open
      aria-labelledby={titleId}
      onClose={busy ? undefined : close}
      className="app-modal"
    >
      {children}
    </Dialog>
  );
}
