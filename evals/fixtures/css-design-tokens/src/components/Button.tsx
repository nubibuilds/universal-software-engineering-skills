import "./Button.css";

type Props = {
  variant?: "primary" | "secondary";
  size?: "sm" | "md" | "lg";
  disabled?: boolean;
  onClick?: () => void;
  children: React.ReactNode;
};

export function Button({ variant = "primary", size = "md", disabled, onClick, children }: Props) {
  return (
    <button className={`btn btn--${variant} btn--${size}`} disabled={disabled} onClick={onClick}>
      {children}
    </button>
  );
}
