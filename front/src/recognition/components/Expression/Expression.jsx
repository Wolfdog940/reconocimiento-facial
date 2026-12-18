const labels = {
  happy: ["😊", "Alegría"],
  neutral: ["😐", "Neutral"],
  surprised: ["😮", "Sorpresa"],
  sad: ["😢", "Tristeza"],
  angry: ["😠", "Enfado"],
  fearful: ["😨", "Miedo"],
  disgust: ["🤢", "Asco"],
};

export const expressions = Object.keys(labels);

export default function Expression({ value }) {
  const label = labels[value];
  if (!label) return null;
  return (
    <>
      <span aria-hidden="true">{label[0]}</span> {label[1]}
    </>
  );
}
