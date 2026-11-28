import "./PrimaryButton.css";

type Props = { kind?: "solid" | "outline"; big?: boolean; onPress?: () => void; children: React.ReactNode };

export function PrimaryButton({ kind = "solid", big, onPress, children }: Props) {
  return (
    <div className={`pbtn pbtn-${kind} ${big ? "pbtn-big" : ""}`} onClick={onPress}>
      {children}
    </div>
  );
}
