interface FeaturePlaceholderPageProps {
  title: string
  description: string
}

export function FeaturePlaceholderPage({
  title,
  description,
}: FeaturePlaceholderPageProps) {
  return (
    <section className="placeholder-panel">
      <p className="eyebrow">KASYNO · MODUŁ</p>
      <h1>{title}</h1>
      <p className="placeholder-copy">{description}</p>
      <span className="status-pill">W przygotowaniu</span>
    </section>
  )
}
