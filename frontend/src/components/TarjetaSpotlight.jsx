import SpotlightCard from './reactbits/SpotlightCard/SpotlightCard'

/**
 * Tarjeta de React Bits adaptada al tema del proyecto.
 * El brillo sigue al cursor; no usa imágenes ni dependencias externas.
 */
export default function TarjetaSpotlight({ children, style, ...props }) {
  return (
    <SpotlightCard
      theme="dark"
      spotlightColor="#818cf8"
      intensity={0.12}
      spotlightSize={320}
      softness={0.72}
      borderGlow={0.5}
      flare={false}
      style={{
        '--spotlight-card-surface': 'rgba(15, 23, 42, 0.62)',
        '--spotlight-card-border': 'rgba(51, 65, 85, 0.9)',
        '--spotlight-card-shadow': '0 28px 70px -40px rgba(2, 6, 23, 0.95)',
        padding: 'clamp(1.25rem, 3vw, 1.6rem)',
        ...style,
      }}
      {...props}
    >
      {children}
    </SpotlightCard>
  )
}
