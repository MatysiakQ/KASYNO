import type { CSSProperties } from 'react'

const pockets = [0,32,15,19,4,21,2,25,17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26]
const sectors = pockets.map((_, i) => {
  const color = i === 0 ? '#3d7356' : i % 2 ? '#a54036' : '#312a28'
  return color + ' ' + (i / 37) + 'turn ' + ((i + 1) / 37) + 'turn'
}).join(', ')

export function WheelArt() {
  return <div className="wheel-art" aria-hidden="true">
    <div className="wheel-rim">
      <div className="wheel-track" style={{ backgroundImage: 'conic-gradient(' + sectors + ')' }}>
        {pockets.map((pocket, index) => <i key={pocket} style={{ '--angle': ((index + .5) / 37) + 'turn' } as CSSProperties}>{pocket}</i>)}
        <div className="wheel-bowl"><b className="wheel-spindle" /></div>
      </div>
    </div>
    <div className="wheel-ball" />
  </div>
}
