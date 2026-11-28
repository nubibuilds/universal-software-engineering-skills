import "./Input.css";

type Props = { value: string; onChange: (v: string) => void; placeholder?: string };

export function Input({ value, onChange, placeholder }: Props) {
  return <input className="input" value={value} placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />;
}
